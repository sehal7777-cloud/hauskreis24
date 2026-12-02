"""Belegeingang und manueller Jahresabgleich. Keine Kostenbuchung durch Upload."""
import io,json
from pathlib import Path
from flask import request,jsonify,abort
from pypdf import PdfReader
from property_module import cents


def install_invoice_portal(app,db,auth,audit,now,general_state,document_access):
    with db() as c:c.executescript('''
CREATE TABLE IF NOT EXISTS invoice_intake(document_id INTEGER PRIMARY KEY REFERENCES documents(id) ON DELETE CASCADE,amount_cents INTEGER,supplier TEXT NOT NULL DEFAULT '',reference TEXT NOT NULL DEFAULT '');
CREATE TABLE IF NOT EXISTS invoice_checks(document_id INTEGER PRIMARY KEY REFERENCES documents(id) ON DELETE CASCADE,year INTEGER NOT NULL,metric TEXT NOT NULL,invoice_cents INTEGER NOT NULL,status TEXT NOT NULL,note TEXT NOT NULL,source_cents INTEGER NOT NULL,updated TEXT NOT NULL,user_id INTEGER NOT NULL REFERENCES users(id));
CREATE TABLE IF NOT EXISTS invoice_check_history(id INTEGER PRIMARY KEY,document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,details TEXT NOT NULL,created TEXT NOT NULL,user_id INTEGER NOT NULL);
''')

    def validate_upload(f):
        form=request.form;manager=request.user['role']=='management'
        if manager:
            if Path(f.filename).suffix.lower()!='.pdf':abort(400,description='Die Hausverwaltung darf ausschließlich PDF-Rechnungen hochladen.')
            if form.get('category')!='invoice' or form.get('audience','all')!='all' or any(form.get(k) not in [None,'','[]'] for k in ['unit_id','record_id','recipients']):abort(403,description='Nur gemeinschaftliche PDF-Rechnungen ohne Wohnungs- oder Empfängerzuordnung zulässig.')
            try:year=int(form.get('document_year',''))
            except (TypeError,ValueError):abort(400,description='Bitte das Abrechnungsjahr angeben.')
            if not 1900<=year<=2200:abort(400,description='Bitte ein gültiges Abrechnungsjahr angeben.')
            try:
                reader=PdfReader(io.BytesIO(f.read()),strict=False)
                if reader.is_encrypted or len(reader.pages)<1 or len(reader.pages)>500:raise ValueError()
            except Exception:abort(400,description='Keine lesbare, unverschlüsselte PDF-Datei. Bitte eine gültige Rechnung als PDF hochladen.')
            finally:f.stream.seek(0)
        if form.get('category')!='invoice':return None
        amount=cents(form.get('invoice_total'))
        supplier=form.get('supplier','').strip();reference=form.get('invoice_reference','').strip()
        if len(supplier)>200 or len(reference)>120 or any(ord(ch)<32 for ch in supplier+reference):abort(400,description='Aussteller oder Rechnungsnummer ist ungültig.')
        return (amount,supplier,reference)
    app.extensions['invoice_upload_validate']=validate_upload

    def annuals(c):
        data=general_state() or {};result=[]
        for record in [data]+data.get('annual_archive',[]):
            annual=record.get('annual')
            if not annual:continue
            year=annual['year'];overrides={r['metric']:dict(r) for r in c.execute("SELECT * FROM property_comparison_values WHERE scope='weg' AND entity_id=0 AND year=? AND kind='actual'",(year,))}
            entries=[]
            for entry in annual.get('entries',[]):
                e=dict(entry);override=overrides.get(e.get('metric'))
                if override:e['cents']=override['value_cents'] if override['coverage_confirmed'] else None
                if e.get('metric'):entries.append(e)
            # Nur bekannte, fachlich abgegrenzte Quellpositionen; keine erfundenen Kategorien.
            result.append({'year':year,'entries':entries})
        from cost_catalog import add_cost_metrics
        definitions=add_cost_metrics({},data if data.get('annual') else None)
        for row in c.execute("SELECT * FROM property_comparison_values WHERE scope='weg' AND entity_id=0 AND kind='actual'"):
            definition=definitions.get(row['metric'])
            if not definition or not definition.get('category'):continue
            annual=next((a for a in result if a['year']==row['year']),None)
            if annual is None:annual={'year':row['year'],'entries':[]};result.append(annual)
            if not any(e['metric']==row['metric'] for e in annual['entries']):annual['entries'].append({'metric':row['metric'],'label':definition['label'],'cents':row['value_cents'] if row['coverage_confirmed'] else None})
        return sorted(result,key=lambda x:x['year'],reverse=True)

    def state(c,user):
        invoices=[];manager=user['role']=='management';sources=annuals(c)
        source_map={(a['year'],e['metric']):e for a in sources for e in a['entries']}
        for row in c.execute("SELECT d.*,i.amount_cents,i.supplier,i.reference FROM documents d LEFT JOIN invoice_intake i ON i.document_id=d.id WHERE d.category='invoice' AND d.audience='all' AND d.unit_id IS NULL AND lower(d.name) LIKE '%.pdf' ORDER BY d.id DESC"):
            d=dict(row)
            if not document_access(d,user):continue
            check=c.execute('SELECT * FROM invoice_checks WHERE document_id=?',(d['id'],)).fetchone();review=dict(check) if check else None
            if review:
                source=source_map.get((review['year'],review['metric']))
                stale=d['document_year']!=review['year'] or (not source or source['cents']!=review['source_cents'])
                if stale:review['status']='recheck'
                if manager:review={k:review[k] for k in ['status','updated']}
            invoices.append({k:d[k] for k in ['id','name','created','user_id','document_year','amount_cents','supplier','reference']}|{'check':review})
        comparisons=[]
        if not manager:
            for annual in sources:
                for entry in annual['entries']:
                    checked=[d for d in invoices if d['check'] and d['check']['year']==annual['year'] and d['check']['metric']==entry['metric'] and d['check']['status']=='reviewed']
                    value=sum(d['check']['invoice_cents'] for d in checked)
                    comparisons.append({'year':annual['year'],'metric':entry['metric'],'label':entry['label'],'annual_cents':entry['cents'],'assigned_cents':value,'count':len(checked),'remaining_cents':None if entry['cents'] is None else entry['cents']-value})
        return {'invoices':invoices,'annuals':[] if manager else sources,'comparisons':comparisons}
    app.extensions['invoice_state']=state

    @app.post('/api/invoices/<int:did>/check')
    @auth('content')
    def invoice_check(did):
        j=request.get_json(silent=True) or {};status=j.get('status');note=j.get('note','');metric=j.get('metric');year=j.get('year');amount=cents(j.get('invoice_total'),True)
        if type(year)!=int or not isinstance(metric,str) or status not in ['reviewed','clarify'] or not isinstance(note,str) or not 10<=len(note.strip())<=3000 or j.get('human_checked') is not True:abort(400,description='Jahr, Kostenposition und Prüfvermerk ausfüllen; den manuellen Abgleich ausdrücklich bestätigen.')
        with db() as c:
            c.execute('BEGIN IMMEDIATE');d=c.execute('SELECT * FROM documents WHERE id=?',(did,)).fetchone()
            if not d:abort(404)
            if not d['name'].lower().endswith('.pdf') or d['category']!='invoice' or d['audience']!='all' or d['unit_id'] is not None or d['document_year']!=year:abort(400,description='Nur gemeinsame Rechnungen mit passendem Dokumentjahr zuordnen. Dokumentjahr gegebenenfalls zuerst korrigieren.')
            source=next((e for a in annuals(c) if a['year']==year for e in a['entries'] if e['metric']==metric and e['cents'] is not None),None)
            if not source:abort(400,description='Für dieses Jahr und diese Kostenposition fehlen bestätigte Gesamtzahlen.')
            payload={'year':year,'metric':metric,'invoice_cents':amount,'status':status,'note':note.strip(),'source_cents':source['cents']}
            c.execute('INSERT INTO invoice_checks VALUES(?,?,?,?,?,?,?,?,?) ON CONFLICT(document_id) DO UPDATE SET year=excluded.year,metric=excluded.metric,invoice_cents=excluded.invoice_cents,status=excluded.status,note=excluded.note,source_cents=excluded.source_cents,updated=excluded.updated,user_id=excluded.user_id',(did,year,metric,amount,status,note.strip(),source['cents'],now(),request.user['id']))
            c.execute('INSERT INTO invoice_check_history(document_id,details,created,user_id) VALUES(?,?,?,?)',(did,json.dumps(payload,ensure_ascii=False),now(),request.user['id']));audit(c,'invoice_checked',f'Dokument {did}; {year}; {metric}; {status}; keine Finanzwerte geändert')
        return jsonify(ok=True,message='Prüfstand gespeichert. Keine Jahreskosten hinzugefügt oder verändert.')

    @app.get('/api/invoices/<int:did>/history')
    @auth()
    def invoice_history(did):
        with db() as c:
            d=c.execute('SELECT * FROM documents WHERE id=?',(did,)).fetchone()
            if not d:abort(404)
            if not document_access(d,request.user):abort(403)
            return jsonify(entries=[dict(r) for r in c.execute('SELECT details,created FROM invoice_check_history WHERE document_id=? ORDER BY id DESC',(did,))])
