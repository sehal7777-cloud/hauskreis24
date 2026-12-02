"""Wohnungsspiegel: explizite Zuordnungen, Centbeträge, getrennte Kostenstufen.
Keine Eigentümerdaten aus externen Listen werden automatisch importiert.
"""
from datetime import date
from decimal import Decimal, InvalidOperation
import json, sqlite3
from flask import request, jsonify, abort, send_file

CATEGORIES={'repair':'Reparatur','investment':'Investition','maintenance':'Wartung','other':'Sonstiges'}
STATUSES={'planned':'Geplant','ordered':'Beauftragt','in_progress':'In Arbeit','completed':'Abgeschlossen','paid':'Bezahlt'}
DOC_CATEGORIES={'annual':'Einzelabrechnung','personal_plan':'Persönlicher Wirtschaftsplan','invoice':'Rechnung','offer':'Angebot','contract':'Vertrag','report':'Bericht','other':'Sonstiges'}

def cents(value, required=False):
    if value is None or str(value).strip()=='':
        if required: abort(400,description='Bitte einen Betrag eingeben.')
        return None
    try:
        # API expects decimal without thousands separators, accepts a decimal comma.
        v=Decimal(str(value).replace(',','.'))
        if not v.is_finite() or v<0 or v>Decimal('99999999.99') or v.as_tuple().exponent < -2: raise ValueError()
        return int(v*100)
    except (ValueError,InvalidOperation): abort(400,description='Beträge bitte positiv mit maximal zwei Nachkommastellen und ohne Tausendertrennzeichen eingeben.')

def eur(v):
    if v is None:return 'Nicht hinterlegt'
    return f'{v/100:,.2f}'.replace(',','~').replace('.',',').replace('~','.')+' EUR'

def install(app,db,auth,fields,rows,audit,now,pdf_doc,preview,upload_dir):
    def access(c,uid,user):
        unit=c.execute('SELECT * FROM property_units WHERE id=?',(uid,)).fetchone()
        if not unit: abort(404)
        if user['role'] in ['admin','member']:return dict(unit)
        if user['role']=='management' and unit['kind']=='house':return dict(unit)
        if user['role']!='admin' and (user['owner_id'] is None or (unit['owner_id']!=user['owner_id'] and not (unit['kind']=='house' and c.execute('SELECT id FROM property_units WHERE parent_id=? AND owner_id=?',(uid,user['owner_id'])).fetchone()))): abort(403)
        return dict(unit)

    with db() as c:
        c.executescript('''
CREATE TABLE IF NOT EXISTS property_units(id INTEGER PRIMARY KEY,code TEXT NOT NULL UNIQUE,house TEXT NOT NULL,floor TEXT NOT NULL DEFAULT '',position TEXT NOT NULL DEFAULT '',area TEXT NOT NULL DEFAULT '',owner_id INTEGER REFERENCES owners(id),note TEXT NOT NULL DEFAULT '',created TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS property_records(id INTEGER PRIMARY KEY,unit_id INTEGER REFERENCES property_units(id),title TEXT NOT NULL,category TEXT NOT NULL,status TEXT NOT NULL,record_date TEXT NOT NULL,contractor TEXT NOT NULL DEFAULT '',invoice_number TEXT NOT NULL DEFAULT '',description TEXT NOT NULL DEFAULT '',planned_cents INTEGER,ordered_cents INTEGER,invoiced_cents INTEGER,paid_cents INTEGER,created TEXT NOT NULL,updated TEXT NOT NULL,user_id INTEGER NOT NULL REFERENCES users(id));
CREATE TABLE IF NOT EXISTS property_allocations(id INTEGER PRIMARY KEY,record_id INTEGER NOT NULL REFERENCES property_records(id),unit_id INTEGER NOT NULL REFERENCES property_units(id),amount_cents INTEGER NOT NULL,basis TEXT NOT NULL,reviewed INTEGER NOT NULL DEFAULT 0,updated TEXT NOT NULL,UNIQUE(record_id,unit_id));
CREATE TABLE IF NOT EXISTS property_statements(id INTEGER PRIMARY KEY,unit_id INTEGER NOT NULL REFERENCES property_units(id),year INTEGER NOT NULL,costs_cents INTEGER NOT NULL,advances_cents INTEGER NOT NULL,status TEXT NOT NULL,note TEXT NOT NULL DEFAULT '',updated TEXT NOT NULL,user_id INTEGER NOT NULL REFERENCES users(id),UNIQUE(unit_id,year));
''')
        if 'kind' not in {r[1] for r in c.execute('PRAGMA table_info(property_units)')}:
            c.execute("ALTER TABLE property_units ADD COLUMN kind TEXT NOT NULL DEFAULT 'unit'")
        cols={r[1] for r in c.execute('PRAGMA table_info(documents)')}
        for k,typ in [('unit_id','INTEGER REFERENCES property_units(id)'),('record_id','INTEGER REFERENCES property_records(id)'),('document_year','INTEGER'),('category',"TEXT NOT NULL DEFAULT 'other'")]:
            if k not in cols:c.execute(f'ALTER TABLE documents ADD COLUMN {k} {typ}')
        if preview and (upload_dir.parent/'weg_general.json').exists() and not c.execute('SELECT id FROM property_units LIMIT 1').fetchone():
            addresses=[f'Dresdener Straße {n}' for n in range(2,13,2)]+[f'Friedrichstraße {n}' for n in range(20,25,2)]
            for address in addresses:
                c.execute("INSERT INTO property_units(code,house,kind,note,created) VALUES(?,?,'house',?,?)",(address,address,'HAUSAKTE: Gebäudeadresse, keine einzelne Wohnung.',now()))
        if preview and not c.execute('SELECT id FROM property_units LIMIT 1').fetchone():
            for i in range(1,9):
                c.execute('INSERT INTO property_units(id,code,house,floor,position,area,owner_id,note,created) VALUES(?,?,?,?,?,?,?,?,?)',(i,'Dresdener Straße 2' if i==1 else f"{'Dresdener Straße' if i<5 else 'Friedrichstraße'} · Akte {i:03d}",'Dresdener Straße 2' if i==1 else ('Dresdener Straße' if i<5 else 'Friedrichstraße'),['Erdgeschoss','1. Obergeschoss','2. Obergeschoss','3. Obergeschoss'][(i-1)%4],'links' if i%2 else 'rechts',str(62+i*3),i,'Fiktive Beispielwohnung, keine Daten aus eurer Eigentümerliste.',now()))
            c.execute('INSERT INTO property_units(id,code,house,floor,position,area,owner_id,note,created) VALUES(9,?,?,?,?,?,?,?,?)',('Friedrichstraße · Akte 012','Friedrichstraße','1. Obergeschoss','rechts','74',2,'Zweite Beispielwohnung derselben Eigentümerpartei.',now()))
            year=date.today().year
            samples=[(1,'Badezimmer: undichten Anschluss erneuert','repair','paid',f'{year}-03-18','Beispiel Sanitär GmbH','DEMO-R-101','Anschluss geprüft und Dichtung erneuert. Alle Angaben sind erfunden.',32000,29500,28560,28560),(1,'Fensterdichtungen erneuern','maintenance','ordered',f'{year}-11-10','Beispiel Fensterbau','', 'Angebot liegt vor; Ausführung ist noch nicht erfolgt.',48000,44500,None,None),(2,'Elektroprüfung der Wohnung','maintenance','completed',f'{year}-09-21','Beispiel Elektro','DEMO-R-102','Fiktive Prüfung der Unterverteilung.',25000,24000,23800,None),(None,'Dach: Reparatur der Anschlussbleche','repair','completed',f'{year}-06-12','Beispiel Dachbau','DEMO-G-201','Gemeinschaftsmaßnahme. Nur ausdrücklich geprüfte Kostenanteile erscheinen in den Wohnungsspiegeln.',600000,550000,528000,400000),(None,'LED-Beleuchtung im Treppenhaus','investment','planned',f'{year}-12-01','Noch offen','','Unverbindliche Planung; kein Auftrag und kein Beschluss aus dieser Beispieldarstellung.',180000,None,None,None)]
            ids=[]
            for vals in samples:
                cur=c.execute('INSERT INTO property_records(unit_id,title,category,status,record_date,contractor,invoice_number,description,planned_cents,ordered_cents,invoiced_cents,paid_cents,created,updated,user_id) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,1)',(*vals,now(),now()));ids.append(cur.lastrowid)
            for uid,amount in [(1,26400),(2,31680),(9,29040)]:c.execute('INSERT INTO property_allocations(record_id,unit_id,amount_cents,basis,reviewed,updated) VALUES(?,?,?,?,1,?)',(ids[3],uid,amount,'FIKTIVER DEMOSCHLÜSSEL. Kein tatsächlicher Verteilungsschlüssel eurer WEG.',now()))
            for uid,cost,advance in [(1,346250,324000),(2,312500,336000),(9,289000,276000)]:c.execute('INSERT INTO property_statements(unit_id,year,costs_cents,advances_cents,status,note,updated,user_id) VALUES(?,?,?,?,?,?,?,1)',(uid,year-1,cost,advance,'checked','Fiktives Zahlenbeispiel. Eingetragen geprüft bedeutet keine externe rechtliche oder rechnerische Prüfung.',now()))
            for uid in [1,2]:
                stored=f'demo-wohnung-{uid}.txt';(upload_dir/stored).write_text('FIKTIVE BEISPIELDATEI\nKeine echte Abrechnung.\nDiese Datei demonstriert den geschützten Zugriff auf eine Wohnungsakte.\n',encoding='utf-8')
                recipients=[r[0] for r in c.execute('SELECT id FROM users WHERE owner_id=? AND approved=1',(uid,))]
                c.execute('INSERT INTO documents(name,stored,size,audience,recipients,created,user_id,unit_id,document_year,category) VALUES(?,?,?,?,?,?,1,?,?,?)',(f'DEMO-Einzelabrechnung-{year-1}-{uid:03d}.txt',stored,(upload_dir/stored).stat().st_size,'unit',json.dumps(recipients),now(),uid,year-1,'annual'))

    def document_access(d,user):
        d=dict(d)
        if user['role']=='admin':return True
        if user['role']=='member':
            if d.get('category')!='personal_plan':return True
            if not d.get('unit_id') or user['owner_id'] is None:return False
            with db() as c:unit=c.execute("SELECT owner_id FROM property_units WHERE id=? AND kind='unit'",(d['unit_id'],)).fetchone()
            return bool(unit and unit['owner_id']==user['owner_id'] and user['id'] in json.loads(d['recipients']))
        if user['role']=='management':return d['user_id']==user['id'] and d['audience']=='all' and d.get('unit_id') is None and d.get('category')=='invoice' and str(d['name']).lower().endswith('.pdf')
        if d.get('unit_id') is not None:
            if user['role']=='management':
                with db() as c:unit=c.execute('SELECT kind FROM property_units WHERE id=?',(d['unit_id'],)).fetchone()
                return bool(unit and unit['kind']=='house' and d['audience']=='all')
            with db() as c:
                unit=c.execute('SELECT owner_id,kind FROM property_units WHERE id=?',(d['unit_id'],)).fetchone()
            if unit and unit['kind']=='house' and d['audience']=='all':return True
            # Both current unit membership and the explicit recipient snapshot are required.
            return bool(unit and user['owner_id'] is not None and unit['owner_id']==user['owner_id'] and user['id'] in json.loads(d['recipients']))
        return d['audience']=='all' or user['id'] in json.loads(d['recipients'])

    def upload_metadata(c,audience,recipients):
        raw=request.form.get('unit_id',''); rawrid=request.form.get('record_id',''); rawyear=request.form.get('document_year','');cat=request.form.get('category','other')
        if cat not in DOC_CATEGORIES:abort(400,description='Unbekannte Dokumentkategorie.')
        try:uid=int(raw) if raw else None;rid=int(rawrid) if rawrid else None;year=int(rawyear) if rawyear else None
        except (ValueError,TypeError):abort(400,description='Ungültige Wohnungs-, Vorgangs- oder Jahresangabe.')
        if year is not None and not 1900<=year<=2200:abort(400,description='Jahr muss zwischen 1900 und 2200 liegen.')
        if cat in ['annual','personal_plan'] and (uid is None or year is None):abort(400,description='Eine persönliche Einzelabrechnung benötigt Wohnung und Abrechnungsjahr. Gesamtabrechnungen als Bericht kennzeichnen.')
        if request.user['role']!='admin' and audience=='selected':abort(403)
        if request.user['role']=='management':
            candidate=c.execute('SELECT kind FROM property_units WHERE id=?',(uid,)).fetchone() if uid is not None else None
            if cat in ['annual','personal_plan'] or audience!='all' or (uid is not None and (not candidate or candidate['kind']!='house')):abort(403)
        if uid is not None:
            unit=access(c,uid,request.user)
            if unit['kind']=='house' and cat in ['annual','personal_plan']:abort(400,description='Persönliche Einzelabrechnungen benötigen eine Wohnungsakte, keine Hausakte.')
            # Personal plan privacy is enforced independently of common content rights.
            audience='all' if unit['kind']=='house' else 'unit'
            recipients=[r['id'] for r in c.execute('SELECT id FROM users WHERE approved=1 AND owner_id=?',(unit['owner_id'],))] if unit['owner_id'] else []
        if rid is not None:
            rec=c.execute('SELECT * FROM property_records WHERE id=?',(rid,)).fetchone()
            if not rec or rec['unit_id']!=uid:abort(400,description='Vorgang und Dokument müssen demselben Bereich zugeordnet sein.')
        return uid,rid,year,cat,audience,recipients

    def state(c,user):
        isadmin=user['role']=='admin';manager=user['role']=='management';oid=user['owner_id']
        # Structure navigation is common to approved owners, private data is not.
        units=rows(c,"SELECT p.*,o.label AS owner_label FROM property_units p LEFT JOIN owners o ON o.id=p.owner_id ORDER BY CASE WHEN p.house LIKE 'Dresd%' THEN 0 ELSE 1 END,length(p.house),p.house,p.code")
        private_ids=set()
        if isadmin or user['role']=='member':private_ids={u['id'] for u in units}
        elif not manager and oid is not None:
            own=[u for u in units if u['owner_id']==oid]
            private_ids={u['id'] for u in own}|{u['parent_id'] for u in own if u.get('parent_id')}
        for index,u in enumerate(units):
            structure_only=not isadmin and u['id'] not in private_ids
            if structure_only and not manager:
                # Allowlist: future private metadata must never leak through navigation.
                clean={k:u.get(k) for k in ('id','code','house','kind','floor','position','parent_id','unit_number')}
                clean.update(owner_id=None,owner_label=None,note='',area='',structure_only=True)
                units[index]=clean
            elif manager:
                u['owner_label']=None;u['owner_id']=None;u['note']=''
            else:u['structure_only']=False
        ids=sorted(private_ids); qs=','.join('?' for _ in ids) or 'NULL'
        recs=rows(c,f'SELECT * FROM property_records WHERE unit_id IS NULL OR unit_id IN ({qs}) ORDER BY record_date DESC,id DESC',ids)
        allocations=rows(c,f'SELECT * FROM property_allocations WHERE unit_id IN ({qs})',ids)
        statements=rows(c,f'SELECT * FROM property_statements WHERE unit_id IN ({qs}) ORDER BY year DESC',ids)
        return {'units':units,'records':recs,'allocations':allocations,'statements':statements}

    @app.post('/api/property/units')
    @auth('content')
    def unit_create():
        j=fields('code','house');code=j['code'].strip();house=j['house'].strip()
        if len(code)>50 or len(house)>150:abort(400,description='Bezeichnung zu lang.')
        try:oid=int(j['owner_id']) if j.get('owner_id') else None
        except (ValueError,TypeError):abort(400,description='Ungültige Eigentümerzuordnung.')
        area=str(j.get('area','')).strip()
        if area:cents(area,True)
        with db() as c:
            if oid and not c.execute('SELECT id FROM owners WHERE id=?',(oid,)).fetchone():abort(400,description='Unbekannte Eigentümerpartei.')
            parent=c.execute("SELECT id FROM property_units WHERE kind='house' AND house=?",(house,)).fetchone()
            try:
                cur=c.execute('INSERT INTO property_units(code,house,floor,position,area,owner_id,note,created,parent_id) VALUES(?,?,?,?,?,?,?,?,?)',(code,house,str(j.get('floor',''))[:100],str(j.get('position',''))[:100],area,oid,str(j.get('note',''))[:3000],now(),parent['id'] if parent else None))
            except sqlite3.IntegrityError:abort(400,description='Diese Wohnungsnummer ist bereits vorhanden.')
            audit(c,'unit_created',f'{cur.lastrowid}: {code}')
        return jsonify(ok=True,id=cur.lastrowid)

    @app.post('/api/property/records')
    @app.post('/api/property/records/<int:rid>')
    @auth('content')
    def record_save(rid=None):
        j=fields('title','category','status','record_date')
        if j['category'] not in CATEGORIES or j['status'] not in STATUSES:abort(400,description='Ungültige Kategorie oder Status.')
        try:date.fromisoformat(j['record_date']);uid=int(j['unit_id']) if j.get('unit_id') else None
        except (ValueError,TypeError):abort(400,description='Ungültige Wohnung oder Datum.')
        amounts={k:cents(j.get(k)) for k in ['planned','ordered','invoiced','paid']}
        if amounts['paid'] is not None and (amounts['invoiced'] is None or amounts['paid']>amounts['invoiced']):abort(400,description='Zahlungen benötigen einen Rechnungsbetrag und dürfen diesen nicht überschreiten.')
        if len(j['title'])>180 or len(str(j.get('description','')))>15000:abort(400,description='Titel oder Beschreibung zu lang.')
        contractor=str(j.get('contractor','')).strip()[:200];invoice=str(j.get('invoice_number','')).strip()[:100]
        if invoice and not contractor:abort(400,description='Zur Rechnungsnummer bitte Auftragnehmer eintragen.')
        with db() as c:
            c.execute('BEGIN IMMEDIATE')
            if uid is not None:access(c,uid,request.user)
            old=c.execute('SELECT * FROM property_records WHERE id=?',(rid,)).fetchone() if rid else None
            if rid and not old:abort(404)
            if old and old['unit_id']!=uid:abort(400,description='Der Wohnungs-/Gemeinschaftsbereich eines Vorgangs kann nach Anlage nicht geändert werden.')
            if invoice and c.execute('SELECT id FROM property_records WHERE lower(invoice_number)=lower(?) AND lower(contractor)=lower(?) AND id!=?',(invoice,contractor,rid or -1)).fetchone():abort(400,description='Diese Rechnungsnummer ist bei diesem Auftragnehmer bereits erfasst. Eine Gemeinschaftsrechnung nur einmal erfassen und Kostenanteile zuordnen.')
            if rid:
                allocated=c.execute('SELECT COALESCE(SUM(amount_cents),0) FROM property_allocations WHERE record_id=?',(rid,)).fetchone()[0]
                if allocated and (amounts['invoiced'] is None or allocated>amounts['invoiced']):abort(400,description='Der Rechnungsbetrag darf die bereits zugeordneten Kostenanteile nicht unterschreiten.')
            vals=(j['title'].strip(),j['category'],j['status'],j['record_date'],contractor,invoice,str(j.get('description','')).strip(),amounts['planned'],amounts['ordered'],amounts['invoiced'],amounts['paid'],now())
            if rid:c.execute('UPDATE property_records SET title=?,category=?,status=?,record_date=?,contractor=?,invoice_number=?,description=?,planned_cents=?,ordered_cents=?,invoiced_cents=?,paid_cents=?,updated=? WHERE id=?',(*vals,rid))
            else:
                cur=c.execute('INSERT INTO property_records(title,category,status,record_date,contractor,invoice_number,description,planned_cents,ordered_cents,invoiced_cents,paid_cents,updated,unit_id,created,user_id) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(*vals,uid,now(),request.user['id']));rid=cur.lastrowid
            audit(c,'property_record_saved',str(rid))
        return jsonify(ok=True,id=rid)

    @app.post('/api/property/allocations')
    @auth('content')
    def allocation_save():
        j=fields('basis');amount=cents(j.get('amount'),True)
        try:uid=int(j.get('unit_id'));rid=int(j.get('record_id'))
        except (ValueError,TypeError):abort(400,description='Bitte Wohnung und Gemeinschaftsvorgang auswählen.')
        if not j.get('reviewed') or len(j['basis'].strip())<8:abort(400,description='Verteilungsschlüssel mit Grundlage dokumentieren und Prüfung bestätigen.')
        with db() as c:
            c.execute('BEGIN IMMEDIATE');access(c,uid,request.user);r=c.execute('SELECT * FROM property_records WHERE id=?',(rid,)).fetchone()
            if not r or r['unit_id'] is not None or r['invoiced_cents'] is None:abort(400,description='Nur einer Gemeinschaftsmaßnahme mit Rechnungsbetrag kann ein Kostenanteil zugeordnet werden.')
            used=c.execute('SELECT COALESCE(SUM(amount_cents),0) FROM property_allocations WHERE record_id=? AND unit_id!=?',(rid,uid)).fetchone()[0]
            if used+amount>r['invoiced_cents']:abort(400,description='Die Summe der Kostenanteile überschreitet die Gemeinschaftsrechnung.')
            c.execute('INSERT INTO property_allocations(record_id,unit_id,amount_cents,basis,reviewed,updated) VALUES(?,?,?,?,1,?) ON CONFLICT(record_id,unit_id) DO UPDATE SET amount_cents=excluded.amount_cents,basis=excluded.basis,reviewed=1,updated=excluded.updated',(rid,uid,amount,j['basis'].strip()[:5000],now()));audit(c,'allocation_saved',f'Vorgang {rid}, Wohnung {uid}')
        return jsonify(ok=True)

    @app.post('/api/property/statements')
    @auth('content')
    def statement_save():
        j=fields('status')
        try:uid=int(j.get('unit_id'));year=int(j.get('year'))
        except (ValueError,TypeError):abort(400,description='Bitte Wohnung und Jahr angeben.')
        if not 1900<=year<=2200 or j['status'] not in ['draft','checked']:abort(400,description='Ungültiges Jahr oder Prüfstatus.')
        costs=cents(j.get('costs'),True);advances=cents(j.get('advances'),True)
        with db() as c:
            unit=access(c,uid,request.user)
            if unit['kind']=='house':abort(400,description='Hausakten sind keine persönlichen Einzelabrechnungen.')
            c.execute('INSERT INTO property_statements(unit_id,year,costs_cents,advances_cents,status,note,updated,user_id) VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(unit_id,year) DO UPDATE SET costs_cents=excluded.costs_cents,advances_cents=excluded.advances_cents,status=excluded.status,note=excluded.note,updated=excluded.updated,user_id=excluded.user_id',(uid,year,costs,advances,j['status'],str(j.get('note',''))[:5000],now(),request.user['id']));audit(c,'statement_saved',f'Wohnung {uid}, Jahr {year}')
        return jsonify(ok=True)

    @app.get('/api/property/units/<int:uid>/report')
    @auth()
    def unit_report(uid):
        rawyear=request.args.get('year','all')
        try:year=None if rawyear=='all' else int(rawyear)
        except ValueError:abort(400,description='Ungültiges Jahr.')
        with db() as c:
            unit=access(c,uid,request.user);p=state(c,request.user)
            own=[r for r in p['records'] if r['unit_id']==uid and (year is None or int(r['record_date'][:4])==year)]
            common={r['id']:r for r in p['records'] if r['unit_id'] is None and (year is None or int(r['record_date'][:4])==year)}
            allocations=[a for a in p['allocations'] if a['unit_id']==uid and a['reviewed'] and a['record_id'] in common]
            statements=[s for s in p['statements'] if s['unit_id']==uid and (year is None or s['year']==year)]
            docs=[dict(d) for d in c.execute('SELECT * FROM documents WHERE unit_id=?',(uid,)) if document_access(d,request.user) and (year is None or d['document_year']==year)]
            docs=app.extensions['personal_plan_filter'](c,docs)
            audit(c,'unit_report_export',f'Wohnung {uid}, Jahr {rawyear}')
        direct=sum(r['invoiced_cents'] or 0 for r in own) if any(r['invoiced_cents'] is not None for r in own) else None;shared=sum(a['amount_cents'] for a in allocations) if allocations else None
        subtotal=(direct or 0)+(shared or 0) if direct is not None or shared is not None else None
        def known_sum(key):return sum(r[key] or 0 for r in own) if any(r[key] is not None for r in own) else None
        blocks=[('',('ÖFFENTLICHE STRUKTURVORSCHAU – KEINE PERSÖNLICHEN EINZELBETRÄGE\n' if preview else '')+unit['house']+'\n'+unit['floor']+' · '+unit['position']+'\nAuswertung: '+(str(year) if year else 'Alle Jahre')+'\nExport: '+now()+' (UTC)'),('Umfang und Grenzen','Manuell dokumentierter Informationsstand, keine vollständige Buchhaltung, kein Nachweis der Richtigkeit einer Jahresabrechnung. Kostenstufen werden getrennt ausgewiesen. Jahresabrechnungen werden nicht zu Maßnahmenkosten addiert. Nur ausdrücklich dokumentierte und als geprüft bestätigte Gemeinschaftsanteile werden übernommen.'),('Dokumentierte Maßnahmenkosten',f'Direkt zugeordnete Rechnungen: {eur(direct)}\nGeprüft hinterlegte Gemeinschaftsanteile: {eur(shared)}\nSumme dieser Maßnahmenpositionen: {eur(subtotal)}\nDirekte Zahlungen: {eur(known_sum("paid_cents"))}\nGeplante Beträge: {eur(known_sum("planned_cents"))}\nBeauftragte Beträge: {eur(known_sum("ordered_cents"))}\nPlanung, Auftrag, Rechnung und Zahlung sind keine zu addierenden Kostenblöcke.')]
        for r in own:blocks.append((r['record_date']+' · '+r['title'],f'{CATEGORIES[r["category"]]} · {STATUSES[r["status"]]}\nAuftragnehmer: {r["contractor"] or "Nicht hinterlegt"}\nRechnungsnummer: {r["invoice_number"] or "Nicht hinterlegt"}\nPlan: {eur(r["planned_cents"])} · Auftrag: {eur(r["ordered_cents"])}\nRechnung: {eur(r["invoiced_cents"])} · Zahlung: {eur(r["paid_cents"])}\n'+r['description']))
        for a in allocations:blocks.append(('Gemeinschaftsanteil · '+common[a['record_id']]['title'],f'Anteil dieser Wohnung: {eur(a["amount_cents"])}\nDokumentierte Grundlage: {a["basis"]}\nEintrag als geprüft bestätigt: {a["updated"]} (UTC). Keine automatische rechtliche Prüfung.'))
        for s in statements:
            balance=s['costs_cents']-s['advances_cents'];blocks.append((f'Abrechnung {s["year"]} · '+('Als geprüft markiert' if s['status']=='checked' else 'Ungeprüfter Entwurf'),f'Hinterlegter Kosten-/Lastenbetrag: {eur(s["costs_cents"])}\nHinterlegte Vorschüsse: {eur(s["advances_cents"])}\nRechnerische Differenz: {eur(abs(balance))} '+('Nachzahlung' if balance>0 else 'Guthaben' if balance<0 else 'ausgeglichen')+'\nNur so belastbar wie die erfassten Ausgangsbeträge; keine Fälligkeits- oder Beschlussfeststellung.\n'+s['note']))
        if app.extensions.get('housing_report_blocks'):
            with db() as c:blocks.extend(app.extensions['housing_report_blocks'](c,uid,year))
        blocks.append(('Zugeordnete Dokumente','\n'.join(f'{d["document_year"] or "Ohne Jahr"} · {DOC_CATEGORIES[d["category"]]} · {d["name"]}' for d in docs) or 'Keine für dieses Konto sichtbaren Dokumente hinterlegt.'))
        return send_file(pdf_doc(('Hausakte' if unit['kind']=='house' else 'Wohnungsspiegel')+' · '+unit['code'],blocks),mimetype='application/pdf',as_attachment=True,download_name=f'Wohnungsspiegel-{uid}-{rawyear}.pdf')

    return state,document_access,upload_metadata
