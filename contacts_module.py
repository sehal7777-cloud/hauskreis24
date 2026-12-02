"""Admin-only Eigentümerkontakte, bestätigter Import und dauerhafte Einzelmail-Warteschlange."""
import csv,io,json,os,re,secrets,hashlib,sqlite3,time
from datetime import datetime,timezone
from flask import request,jsonify,abort

EMAIL=re.compile(r'^[A-Za-z0-9.!#$%&\x27*+/=?^_`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?\.[A-Za-z]{2,63}$')
def email_value(value):
    if not isinstance(value,str):raise ValueError('E-Mail-Adresse muss Text sein.')
    value=value.strip()
    if value and (len(value)>254 or not EMAIL.fullmatch(value) or '..' in value or any(x in value for x in '\r\n,;<>')):raise ValueError('Bitte genau eine gültige E-Mail-Adresse eintragen.')
    return value

def normalize_rows(data):
    if not isinstance(data,list) or not 1<=len(data)<=300:raise ValueError('Bitte 1 bis 300 Eigentümerzeilen importieren.')
    out=[];seen=set();unit_seen=set()
    for n,row in enumerate(data,1):
        if not isinstance(row,dict):raise ValueError(f'Zeile {n}: ungültiger Datensatz.')
        cleaned={k:str(row.get(k,'') or '').strip() for k in ['label','address','house','units','email','notes','source_key']}
        for k,limit in [('label',300),('address',500),('house',300),('units',300),('notes',3000),('source_key',200)]:
            if len(cleaned[k])>limit:raise ValueError(f'Zeile {n}: {k} zu lang.')
        if not cleaned['label'] or not cleaned['house'] or not cleaned['units']:raise ValueError(f'Zeile {n}: Name, Haus und Einheiten fehlen.')
        cleaned['email']=email_value(cleaned['email'])
        units=re.findall(r'254/\d{3}',cleaned['units'])
        if units:
            if len(units)!=len(set(units)) or unit_seen.intersection(units):raise ValueError(f'Zeile {n}: Einheiten mehrfach zugeordnet.')
            unit_seen.update(units)
        key=cleaned['source_key'] or 'contact:'+hashlib.sha256((cleaned['label']+'|'+cleaned['units']).encode()).hexdigest()[:32]
        if key in seen:raise ValueError(f'Zeile {n}: doppelte Partei.')
        seen.add(key);cleaned['source_key']=key;out.append(cleaned)
    return out

def smtp_ready():
    # Kompatibler Funktionsname fuer bestehende Oberflaeche; unterstuetzt auch HTTPS.
    from mail_transport import mail_ready
    return mail_ready()

def install_contacts(app,db,auth,audit,now,preview):
    with db() as c:
        cols={r[1] for r in c.execute('PRAGMA table_info(owners)')}
        for key,definition in [('email',"TEXT NOT NULL DEFAULT ''"),('notes',"TEXT NOT NULL DEFAULT ''"),('source_key','TEXT')]:
            if key not in cols:c.execute(f'ALTER TABLE owners ADD COLUMN {key} {definition}')
        c.executescript('''
CREATE UNIQUE INDEX IF NOT EXISTS owners_source_key ON owners(source_key) WHERE source_key IS NOT NULL;
CREATE TABLE IF NOT EXISTS contact_imports(token TEXT PRIMARY KEY,user_id INTEGER NOT NULL,rows_json TEXT NOT NULL,created REAL NOT NULL,committed INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS mail_batches(id TEXT PRIMARY KEY,user_id INTEGER NOT NULL,subject TEXT NOT NULL,body TEXT NOT NULL,created TEXT NOT NULL,confirmed INTEGER NOT NULL DEFAULT 0,confirmed_at TEXT);
CREATE TABLE IF NOT EXISTS mail_items(id INTEGER PRIMARY KEY,batch_id TEXT NOT NULL REFERENCES mail_batches(id),email TEXT NOT NULL,label TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'draft',error TEXT NOT NULL DEFAULT '',message_id TEXT NOT NULL,updated TEXT NOT NULL,UNIQUE(batch_id,email));
''')

    def fail(e):abort(400,description=str(e))
    def batch_data(c,bid):
        b=c.execute('SELECT * FROM mail_batches WHERE id=?',(bid,)).fetchone()
        if not b:abort(404)
        d=dict(b);d['items']=[dict(r) for r in c.execute('SELECT id,email,label,status,error FROM mail_items WHERE batch_id=? ORDER BY id',(bid,))]
        d['can_send']=not preview and smtp_ready();return d

    @app.get('/api/admin/contacts/status')
    @auth(True)
    def contact_status():
        with db() as c:
            totals=dict(c.execute("SELECT count(*) AS parties,sum(CASE WHEN email!='' THEN 1 ELSE 0 END) AS with_email FROM owners WHERE id NOT IN (SELECT owner_id FROM retired_owners)").fetchone())
            batches=[dict(r) for r in c.execute('SELECT b.id,b.subject,b.created,b.confirmed,count(i.id) AS recipients,sum(i.status=\'accepted\') AS accepted,sum(i.status=\'queued\') AS queued,sum(i.status IN (\'failed\',\'unknown\')) AS failed FROM mail_batches b JOIN mail_items i ON i.batch_id=b.id GROUP BY b.id ORDER BY b.created DESC LIMIT 10')]
        return jsonify(preview=preview,can_send=not preview and smtp_ready(),smtp_configured=smtp_ready(),totals=totals,batches=batches)

    @app.post('/api/admin/contacts/<int:oid>')
    @auth(True)
    def contact_update(oid):
        j=request.get_json(silent=True) or {}
        try:email=email_value(j.get('email',''))
        except ValueError as e:fail(e)
        if preview and email and not email.lower().endswith(('.test','.invalid','@example.com','@example.org')):abort(400,description='In der öffentlichen Vorschau nur fiktive Testadressen verwenden.')
        with db() as c:
            if not c.execute('SELECT id FROM owners WHERE id=? AND id NOT IN (SELECT owner_id FROM retired_owners)',(oid,)).fetchone():abort(404)
            c.execute('UPDATE owners SET email=? WHERE id=?',(email,oid));audit(c,'owner_contact_updated',f'Partei {oid}; E-Mail aktualisiert')
        return jsonify(ok=True)

    @app.post('/api/admin/contacts/import/preview')
    @auth(True)
    def import_preview():
        if preview:abort(403,description='Echte Eigentümerimporte sind in der öffentlichen Vorschau gesperrt. Bitte geschützten Echtbetrieb verwenden.')
        try:
            if request.is_json:data=(request.get_json(silent=True) or {}).get('rows')
            else:
                f=request.files.get('file')
                if not f:raise ValueError('Bitte CSV- oder JSON-Datei auswählen.')
                raw=f.read(1_000_001)
                if len(raw)>1_000_000:raise ValueError('Importdatei maximal 1 MB.')
                text=raw.decode('utf-8-sig')
                data=json.loads(text) if f.filename.lower().endswith('.json') else list(csv.DictReader(io.StringIO(text),delimiter=';'))
            data=normalize_rows(data)
        except (ValueError,UnicodeError,TypeError) as e:fail(e)
        token=secrets.token_urlsafe(32)
        with db() as c:
            c.execute('DELETE FROM contact_imports WHERE created<?',(time.time()-3600,))
            existing={r[0] for r in c.execute('SELECT source_key FROM owners WHERE source_key IS NOT NULL')}
            overlap=[]
            oldunits={u for r in c.execute('SELECT units FROM owners') for u in re.findall(r'254/\d{3}',r[0])}
            for row in data:
                if row['source_key'] in existing:overlap.append(row['source_key'])
                elif oldunits.intersection(re.findall(r'254/\d{3}',row['units'])):raise_error='Einheiten existieren bereits. Bitte Zuordnungen manuell prüfen.';abort(400,description=raise_error)
            c.execute('INSERT INTO contact_imports VALUES(?,?,?,?,0)',(token,request.user['id'],json.dumps(data,ensure_ascii=False),time.time()))
            audit(c,'owner_import_preview',f'{len(data)} Parteien vorbereitet; keine Konten/Stimmrechte angelegt')
        return jsonify(token=token,rows=data,total=len(data),new=len(data)-len(overlap),skipped=len(overlap),missing_email=sum(not r['email'] for r in data),missing_address=sum(not r['address'] for r in data))

    @app.post('/api/admin/contacts/import/commit')
    @auth(True)
    def import_commit():
        if preview:abort(403)
        j=request.get_json(silent=True) or {}
        if j.get('confirm') is not True:abort(400,description='Bitte Import ausdrücklich bestätigen.')
        with db() as c:
            c.execute('BEGIN IMMEDIATE');r=c.execute('SELECT * FROM contact_imports WHERE token=? AND user_id=?',(j.get('token',''),request.user['id'])).fetchone()
            if not r or r['committed'] or r['created']<time.time()-1800:abort(400,description='Importvorschau abgelaufen oder bereits verwendet.')
            data=normalize_rows(json.loads(r['rows_json']));added=0;skipped=0
            for row in data:
                if c.execute('SELECT id FROM owners WHERE source_key=?',(row['source_key'],)).fetchone():skipped+=1;continue
                oldunits={u for x in c.execute('SELECT units FROM owners') for u in re.findall(r'254/\d{3}',x[0])}
                if oldunits.intersection(re.findall(r'254/\d{3}',row['units'])):abort(400,description='Zuordnungen haben sich geändert. Import erneut prüfen.')
                c.execute('INSERT INTO owners(label,address,house,units,verified,email,notes,source_key) VALUES(?,?,?,?,0,?,?,?)',tuple(row[k] for k in ['label','address','house','units','email','notes','source_key']));added+=1
            c.execute('UPDATE contact_imports SET committed=1,rows_json=\'[]\' WHERE token=?',(j['token'],));audit(c,'owners_imported',f'{added} ungeprüfte Parteien angelegt, {skipped} bestehende übersprungen')
        return jsonify(ok=True,added=added,skipped=skipped)

    # Getrennter Kontaktabgleich: niemals Benutzer-/Zugangstabellen aendern.
    with db() as c:c.execute('CREATE TABLE IF NOT EXISTS contact_email_imports(token TEXT PRIMARY KEY,user_id INTEGER NOT NULL,payload TEXT NOT NULL,created REAL NOT NULL,used INTEGER NOT NULL DEFAULT 0)')

    def email_import_rows():
        if request.is_json:data=(request.get_json(silent=True) or {}).get('rows')
        else:
            f=request.files.get('file')
            if not f:raise ValueError('Bitte private CSV-/JSON-Datei auswaehlen.')
            raw=f.read(1_000_001)
            if len(raw)>1_000_000:raise ValueError('Importdatei maximal 1 MB.')
            text=raw.decode('utf-8-sig');data=json.loads(text) if (f.filename or '').lower().endswith('.json') else list(csv.DictReader(io.StringIO(text),delimiter=';'))
        return normalize_rows(data)

    @app.post('/api/admin/contacts/emails/preview')
    @auth(True)
    def email_import_preview():
        if preview:abort(403,description='Private Kontakte nur in der geschuetzten Installation abgleichen.')
        try:data=email_import_rows()
        except (ValueError,UnicodeError,TypeError) as e:fail(e)
        changes=[];unmatched=[];unchanged=0;missing=0
        def namekey(label):return ' '.join(label.casefold().split())
        with db() as c:
            owners=[dict(r) for r in c.execute('SELECT * FROM owners WHERE id NOT IN (SELECT owner_id FROM retired_owners)')]
            for row in data:
                if not row['email']:missing+=1;continue
                units=set(re.findall(r'254/\d{3}',row['units']))
                found=[o for o in owners if o['source_key']==row['source_key']]
                if not found and units:found=[o for o in owners if set(re.findall(r'254/\d{3}',o['units']))==units and namekey(o['label'])==namekey(row['label'])]
                if len(found)!=1 or not units or set(re.findall(r'254/\d{3}',found[0]['units']))!=units or namekey(found[0]['label'])!=namekey(row['label']):
                    unmatched.append({'label':row['label'],'units':row['units']});continue
                o=found[0]
                if o['email'].casefold()==row['email'].casefold():unchanged+=1;continue
                changes.append({'id':o['id'],'label':o['label'],'units':o['units'],'source_key':o['source_key'],'old_email':o['email'],'new_email':row['email']})
            if len({x['id'] for x in changes})!=len(changes):abort(400,description='Partei im E-Mail-Abgleich mehrfach enthalten.')
            token=secrets.token_urlsafe(32)
            c.execute('DELETE FROM contact_email_imports WHERE created<?',(time.time()-3600,))
            c.execute('INSERT INTO contact_email_imports VALUES(?,?,?,?,0)',(token,request.user['id'],json.dumps(changes),time.time()))
            audit(c,'owner_email_import_preview',f'{len(changes)} Kontaktadressen vorbereitet; kein Versand/keine Konten')
        return jsonify(token=token,changes=changes,total=len(data),missing=missing,unchanged=unchanged,unmatched=unmatched,replacements=sum(bool(x['old_email']) for x in changes))

    @app.post('/api/admin/contacts/emails/commit')
    @auth(True)
    def email_import_commit():
        if preview:abort(403)
        j=request.get_json(silent=True) or {}
        if j.get('confirm') is not True:abort(400,description='E-Mail-Zuordnung ausdruecklich bestaetigen.')
        with db() as c:
            c.execute('BEGIN IMMEDIATE')
            draft=c.execute('SELECT * FROM contact_email_imports WHERE token=? AND user_id=?',(str(j.get('token','')),request.user['id'])).fetchone()
            if not draft or draft['used'] or draft['created']<time.time()-1800:abort(409,description='Vorschau abgelaufen oder bereits verwendet; erneut pruefen.')
            changes=json.loads(draft['payload'])
            if any(x['old_email'] for x in changes) and j.get('replace_existing') is not True:abort(409,description='Abweichende vorhandene E-Mail-Adressen: Ersetzen gesondert bestaetigen oder abbrechen.')
            for x in changes:
                row=c.execute('SELECT * FROM owners WHERE id=?',(x['id'],)).fetchone()
                if not row or any(row[k]!=x[k] for k in ['label','units','source_key']) or row['email']!=x['old_email']:abort(409,description='Eigentuemerdaten inzwischen geaendert. Bitte neue Vorschau erstellen.')
            for x in changes:c.execute('UPDATE owners SET email=? WHERE id=?',(x['new_email'],x['id']))
            c.execute("UPDATE contact_email_imports SET used=1,payload='[]' WHERE token=?",(draft['token'],))
            audit(c,'owner_emails_imported',f'{len(changes)} Kontaktadressen bestaetigt; keine Kontoanlage/Zugangsfreigabe/Versand')
        return jsonify(ok=True,updated=len(changes))

    @app.post('/api/admin/mail/preview')
    @auth(True)
    def mail_preview():
        j=request.get_json(silent=True) or {};subject=j.get('subject');body=j.get('body')
        if not isinstance(subject,str) or not subject.strip() or len(subject)>180 or '\n' in subject or '\r' in subject:abort(400,description='Bitte einen gültigen Betreff eingeben (max. 180 Zeichen).')
        if not isinstance(body,str) or not body.strip() or len(body)>20000:abort(400,description='Bitte Nachricht mit 1 bis 20.000 Zeichen eingeben.')
        with db() as c:
            if j.get('all') is True:owners=[dict(r) for r in c.execute('SELECT id,label,email FROM owners WHERE id NOT IN (SELECT owner_id FROM retired_owners) ORDER BY id')]
            else:
                ids=j.get('owner_ids')
                if not isinstance(ids,list) or not ids or len(ids)>300 or any(type(x)!=int for x in ids):abort(400,description='Bitte Eigentümer auswählen.')
                owners=[dict(r) for r in c.execute('SELECT id,label,email FROM owners WHERE id NOT IN (SELECT owner_id FROM retired_owners) AND id IN ('+','.join('?' for _ in ids)+')',ids)]
                if len(owners)!=len(set(ids)):abort(400,description='Eigentümerauswahl nicht mehr aktuell.')
            unique={};missing=[]
            for row in owners:
                try:em=email_value(row['email'])
                except ValueError:em=''
                if not em:missing.append({'id':row['id'],'label':row['label']});continue
                if preview and not em.lower().endswith(('.test','.invalid','@example.com','@example.org')):continue
                unique.setdefault(em.lower(),{'email':em,'label':row['label']})
            if not unique:return jsonify(error='Für diese Auswahl sind noch keine gültigen E-Mail-Adressen hinterlegt.',missing=missing),400
            bid=secrets.token_hex(16);c.execute('INSERT INTO mail_batches(id,user_id,subject,body,created) VALUES(?,?,?,?,?)',(bid,request.user['id'],subject.strip(),body,now()))
            for row in unique.values():c.execute('INSERT INTO mail_items(batch_id,email,label,message_id,updated) VALUES(?,?,?,?,?)',(bid,row['email'],row['label'],f'<{secrets.token_hex(20)}@hauskreis.local>',now()))
            audit(c,'mail_draft_created',f'Entwurf {bid}; {len(unique)} eindeutige Empfänger; {len(missing)} ohne E-Mail')
            result=batch_data(c,bid)
        result['missing']=missing;result['duplicates_removed']=len(owners)-len(missing)-len(unique);return jsonify(result)

    @app.post('/api/admin/mail/<bid>/send')
    @auth(True)
    def mail_send(bid):
        if preview:abort(403,description='Kein E-Mail-Versand aus der öffentlichen Testvorschau.')
        if not smtp_ready():return jsonify(error='Versand nicht eingerichtet: Maildienst und Freigabe konfigurieren. Sammelversand benoetigt zusaetzlich den Mail-Worker.'),503
        j=request.get_json(silent=True) or {}
        if j.get('confirm') is not True:abort(400,description='Versand bitte ausdrücklich bestätigen.')
        with db() as c:
            c.execute('BEGIN IMMEDIATE');b=batch_data(c,bid)
            if b['user_id']!=request.user['id']:abort(403)
            if not b['confirmed']:
                c.execute('UPDATE mail_batches SET confirmed=1,confirmed_at=? WHERE id=?',(now(),bid));c.execute("UPDATE mail_items SET status='queued',updated=? WHERE batch_id=? AND status='draft'",(now(),bid));audit(c,'mail_queued',f'Bestätigter Auftrag {bid}; {len(b["items"])} Einzelmails')
        return jsonify(ok=True,queued=len(b['items']),message='Versandauftrag gespeichert. Der Mail-Worker übernimmt die Einzelmails; dies ist noch keine Zustellbestätigung.')

    @app.get('/api/admin/mail/<bid>')
    @auth(True)
    def mail_status(bid):
        with db() as c:return jsonify(batch_data(c,bid))
