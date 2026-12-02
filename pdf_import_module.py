"""Admin-only, zweistufiger PDF-Kostenimport vorhandener Dokumente.
Keine Rohtexte persistieren, keine externe API, keine Originalfreigabe.
"""
import hashlib,json,secrets,subprocess,sys,time,threading
from pathlib import Path
from flask import request,jsonify,abort
from comparison_module import METRICS

_LOCK=threading.BoundedSemaphore(1)

def install_pdf_import(app,db,auth,audit,now,preview,upload):
    with db() as c:c.executescript('''
CREATE TABLE IF NOT EXISTS pdf_import_drafts(token TEXT PRIMARY KEY,user_id INTEGER NOT NULL,document_id INTEGER NOT NULL,sha256 TEXT NOT NULL,payload TEXT NOT NULL,snapshot TEXT NOT NULL,expires REAL NOT NULL,used INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS pdf_import_sources(year INTEGER NOT NULL,scope TEXT NOT NULL,entity_id INTEGER NOT NULL,kind TEXT NOT NULL,metric TEXT NOT NULL,document_id INTEGER NOT NULL,sha256 TEXT NOT NULL,page INTEGER,shared_total INTEGER NOT NULL DEFAULT 0,updated TEXT NOT NULL,PRIMARY KEY(year,scope,entity_id,kind,metric));
CREATE TABLE IF NOT EXISTS pdf_import_history(id INTEGER PRIMARY KEY,document_id INTEGER NOT NULL,sha256 TEXT NOT NULL,user_id INTEGER NOT NULL,year INTEGER NOT NULL,kind TEXT NOT NULL,community INTEGER NOT NULL,unit_id INTEGER,rows_count INTEGER NOT NULL,created TEXT NOT NULL);
''')

    def docpath(d):
        path=(Path(upload)/d['stored']).resolve()
        if path.parent!=Path(upload).resolve() or not path.is_file() or path.stat().st_size>15*1024*1024:abort(400,description='PDF fehlt oder Dateigroesse ungueltig.')
        with path.open('rb') as f:
            if f.read(5)!=b'%PDF-':abort(400,description='Keine PDF-Datei.')
        return path
    def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
    def snapshot(c):
        # Erkennt auch manuelle Aenderungen seit der Vorschau; lieber neu pruefen als still ueberschreiben.
        return hashlib.sha256(json.dumps({'comparison':[list(r) for r in c.execute('SELECT * FROM property_comparison_values ORDER BY id')],'financials':[list(r) for r in c.execute('SELECT * FROM property_financials ORDER BY id')]},sort_keys=True).encode()).hexdigest()
    def fail_preview():
        if preview:abort(403,description='Finanzimport nur in der geschuetzten Installation, nicht in der oeffentlichen Vorschau.')

    @app.post('/api/documents/<int:did>/cost-preview')
    @auth('content')
    def cost_preview(did):
        fail_preview()
        with db() as c:
            d=c.execute('SELECT * FROM documents WHERE id=?',(did,)).fetchone()
            if d and not app.extensions['content_document_access'](d,request.user):abort(403)
            app.extensions['personal_plan_require_active'](c,d)
            if not d:abort(404)
            d=dict(d)
        path=docpath(d);sha=digest(path)
        if not _LOCK.acquire(blocking=False):abort(429,description='Es wird bereits ein PDF ausgewertet. Bitte kurz warten.')
        try:
            run=subprocess.run([sys.executable,str(Path(__file__).with_name('pdf_cost_parser.py')),str(path)],capture_output=True,text=True,timeout=25,check=True)
            parsed=json.loads(run.stdout)
        except (subprocess.SubprocessError,ValueError):
            return jsonify(ready=False,rows=[],errors=['PDF konnte innerhalb der Sicherheitsgrenzen nicht ausgewertet werden. Keine Werte uebernommen.']),200
        finally:_LOCK.release()
        if not parsed.get('ready'):return jsonify(parsed)
        if digest(path)!=sha:abort(409,description='Datei waehrend der Pruefung veraendert. Bitte erneut pruefen.')
        if any(r['metric'] not in METRICS or METRICS[r['metric']]['kind']!=parsed['kind'] for r in parsed['rows']):abort(400,description='Kostenart ist nicht im Vergleichskatalog.')
        with db() as c:
            unit=None
            if parsed.get('unit_number') is not None:
                found=c.execute("SELECT id,code,house,unit_number FROM property_units WHERE kind='unit' AND unit_number=?",(parsed['unit_number'],)).fetchall()
                if len(found)==1:unit=dict(found[0])
            if d.get('unit_id') and (not unit or d['unit_id']!=unit['id']):
                unit=None;parsed['warnings'].append('Wohnungszuordnung des Dokuments widerspricht der PDF-Angabe. Persoenlicher Import gesperrt; Zuordnung zuerst berichtigen.')
            parsed['unit']=unit
            parsed['existing']=[]
            for row in parsed['rows']:
                own_plan=parsed['kind']!='plan' or request.user['role']=='admin' or (unit and request.user['owner_id'] is not None and c.execute('SELECT owner_id FROM property_units WHERE id=?',(unit['id'],)).fetchone()[0]==request.user['owner_id'])
                for scope,eid in [('weg',0)]+([('unit',unit['id'])] if unit and own_plan else []):
                    old=c.execute('SELECT value_cents FROM property_comparison_values WHERE year=? AND scope=? AND entity_id=? AND kind=? AND metric=?',(parsed['year'],scope,eid,parsed['kind'],row['metric'])).fetchone()
                    if old:parsed['existing'].append({'scope':scope,'metric':row['metric'],'value_cents':old[0]})
            if unit:
                f=c.execute('SELECT values_json FROM property_financials WHERE unit_id=? AND year=?',(unit['id'],parsed['year'])).fetchone()
                parsed['existing_financials']=json.loads(f[0]) if f else {}
            token=secrets.token_urlsafe(32)
            c.execute('DELETE FROM pdf_import_drafts WHERE expires<?',(time.time(),))
            c.execute('INSERT INTO pdf_import_drafts VALUES(?,?,?,?,?,?,?,0)',(token,request.user['id'],did,sha,json.dumps(parsed),snapshot(c),time.time()+1800))
            audit(c,'pdf_cost_preview',f'Dokument {did}; {parsed["year"]}; {parsed["kind"]}')
        return jsonify(**parsed,token=token,document_id=did)

    @app.post('/api/documents/<int:did>/cost-confirm')
    @auth('content')
    def cost_confirm(did):
        fail_preview();j=request.get_json(silent=True) or {}
        if j.get('reviewed') is not True or not(j.get('community') is True or j.get('personal') is True):abort(400,description='Werte pruefen und mindestens einen Zielbereich bestaetigen.')
        with db() as c:
            c.execute('BEGIN IMMEDIATE')
            draft=c.execute('SELECT * FROM pdf_import_drafts WHERE token=? AND document_id=? AND user_id=?',(str(j.get('token','')),did,request.user['id'])).fetchone()
            if not draft or draft['used'] or draft['expires']<time.time():abort(409,description='Pruefansicht abgelaufen oder bereits uebernommen. Bitte erneut auswerten.')
            if snapshot(c)!=draft['snapshot']:abort(409,description='Finanzwerte wurden inzwischen geaendert. Bitte neue Pruefansicht oeffnen.')
            d=c.execute('SELECT * FROM documents WHERE id=?',(did,)).fetchone()
            if d and not app.extensions['content_document_access'](d,request.user):abort(403)
            app.extensions['personal_plan_require_active'](c,d)
            if not d or digest(docpath(d))!=draft['sha256']:abort(409,description='Quelldokument fehlt oder wurde geaendert.')
            p=json.loads(draft['payload']);unit=p.get('unit');targets=[]
            if j.get('community') is True:targets.append(('weg',0,'total'))
            if j.get('personal') is True:
                if not unit:abort(400,description='Keine sichere Wohnungszuordnung vorhanden.')
                u=c.execute("SELECT * FROM property_units WHERE id=? AND kind='unit'",(unit['id'],)).fetchone()
                if not u or u['unit_number']!=p['unit_number'] or (d['unit_id'] and d['unit_id']!=u['id']):abort(409,description='Wohnungszuordnung hat sich geaendert.')
                if p['kind']=='plan' and request.user['role']=='member' and (request.user['owner_id'] is None or u['owner_id']!=request.user['owner_id']):abort(403)
                targets.append(('unit',unit['id'],'share'))
            conflicts=False
            for scope,eid,col in targets:
                for row in p['rows']:
                    old=c.execute('SELECT value_cents FROM property_comparison_values WHERE year=? AND scope=? AND entity_id=? AND kind=? AND metric=?',(p['year'],scope,eid,p['kind'],row['metric'])).fetchone()
                    if old and old[0]!=row[col]:conflicts=True
            if unit and j.get('personal') is True and p['kind']=='actual':
                for row in p['rows']:
                    field=METRICS[row['metric']]['field'];old=p.get('existing_financials',{}).get(field)
                    if field and old is not None and old!=row['share']:conflicts=True
            if conflicts and j.get('replace_existing') is not True:abort(409,description='Abweichende vorhandene Werte. Ersetzen ausdruecklich bestaetigen oder abbrechen.')
            count=0
            for scope,eid,col in targets:
                source=f'Gepruefter PDF-Import · Dokument {did} · '+('WEG-Gesamtspalte' if scope=='weg' else 'Ihr Anteil')
                oldf=c.execute('SELECT values_json,source_label,note FROM property_financials WHERE unit_id=? AND year=?',(eid,p['year'])).fetchone() if scope=='unit' and p['kind']=='actual' else None
                vals=json.loads(oldf[0]) if oldf else {}
                for row in p['rows']:
                    note=('Planwert; keine Ist-Ausgabe. ' if p['kind']=='plan' else 'Laut Abrechnung, kein Banknachweis. ')+('PDF-Seite '+str(row['page']) if row['page'] else 'Aus geprueften Kostenpositionen berechnete Summe.')+' Enthaltene Positionen nicht doppelt addieren.'
                    c.execute('INSERT INTO property_comparison_values(year,scope,entity_id,kind,metric,value_cents,coverage_confirmed,source_label,note,updated) VALUES(?,?,?,?,?,?,1,?,?,?) ON CONFLICT(year,scope,entity_id,kind,metric) DO UPDATE SET value_cents=excluded.value_cents,coverage_confirmed=1,source_label=excluded.source_label,note=excluded.note,updated=excluded.updated',(p['year'],scope,eid,p['kind'],row['metric'],row[col],source,note,now()))
                    c.execute('INSERT INTO pdf_import_sources VALUES(?,?,?,?,?,?,?,?,?,?) ON CONFLICT(year,scope,entity_id,kind,metric) DO UPDATE SET document_id=excluded.document_id,sha256=excluded.sha256,page=excluded.page,shared_total=excluded.shared_total,updated=excluded.updated',(p['year'],scope,eid,p['kind'],row['metric'],did,draft['sha256'],row['page'],int(scope=='weg'),now()))
                    if scope=='unit' and p['kind']=='actual' and METRICS[row['metric']]['field']:vals[METRICS[row['metric']]['field']]=row[col]
                    count+=1
                if scope=='unit' and p['kind']=='actual':
                    imported_fields={METRICS[row['metric']]['field'] for row in p['rows'] if METRICS[row['metric']]['field']}
                    has_other=any(key not in imported_fields and value is not None for key,value in vals.items())
                    financial_source='Mehrere dokumentierte Quellen; siehe Hinweise' if has_other and oldf else source
                    financial_note='Importierte Kostenwerte: '+source+'. Andere vorhandene Kontofelder unveraendert.'
                    if oldf and has_other:
                        financial_note+=' Bisherige Quelle anderer Kontofelder: '+oldf['source_label']+'. '+oldf['note']
                    c.execute('INSERT INTO property_financials(unit_id,year,values_json,source_label,note,updated) VALUES(?,?,?,?,?,?) ON CONFLICT(unit_id,year) DO UPDATE SET values_json=excluded.values_json,source_label=excluded.source_label,note=excluded.note,updated=excluded.updated',(eid,p['year'],json.dumps(vals),financial_source,financial_note[:5000],now()))
            c.execute('INSERT OR IGNORE INTO property_years VALUES(?,?)',(p['year'],now()))
            c.execute('INSERT INTO pdf_import_history(document_id,sha256,user_id,year,kind,community,unit_id,rows_count,created) VALUES(?,?,?,?,?,?,?,?,?)',(did,draft['sha256'],request.user['id'],p['year'],p['kind'],int(j.get('community') is True),unit['id'] if j.get('personal') is True else None,count,now()))
            c.execute('UPDATE pdf_import_drafts SET used=1 WHERE token=?',(draft['token'],));audit(c,'pdf_cost_confirmed',f'Dokument {did}; {p["year"]}; {p["kind"]}; {count} Werte')
        return jsonify(ok=True,rows_count=count,year=p['year'],kind=p['kind'])
