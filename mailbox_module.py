"""Shared reviewed contact book and private send-only mailbox connections.
All new tables are additive. Secrets/pending messages encrypted; no inbox access.
"""
import os,json,time,secrets,hashlib,hmac,base64,csv,io,re,zipfile
from urllib.parse import urlencode,urlsplit
from pathlib import Path
from flask import request,jsonify,abort,redirect,session
from cryptography.fernet import Fernet,InvalidToken
from contacts_module import email_value
import personal_mail_transport as transport
import portal_mail_transport as portal_transport

MAX_ATTACH=2500000

def install_mailboxes(app,db,auth,audit,now,preview,limited):
    key=app.secret_key.encode() if isinstance(app.secret_key,str) else app.secret_key
    cipher=Fernet(base64.urlsafe_b64encode(hmac.new(key,b'hauskreis-mailboxes-v1',hashlib.sha256).digest()))
    def enc(data):return cipher.encrypt(json.dumps(data,ensure_ascii=False).encode()).decode()
    def dec(data):
        try:return json.loads(cipher.decrypt(data.encode()))
        except (InvalidToken,ValueError,TypeError):abort(409,description='Gesicherte Postfachdaten nicht lesbar. Verbindung neu einrichten; SECRET_KEY erhalten.')
    with db() as c:c.executescript('''
CREATE TABLE IF NOT EXISTS mail_book(id INTEGER PRIMARY KEY,label TEXT NOT NULL,units TEXT NOT NULL DEFAULT '',email TEXT NOT NULL COLLATE NOCASE,owner_id INTEGER REFERENCES owners(id),crossed INTEGER NOT NULL DEFAULT 0,published INTEGER NOT NULL DEFAULT 0,note TEXT NOT NULL DEFAULT '',updated TEXT NOT NULL,UNIQUE(label,email));
CREATE TABLE IF NOT EXISTS mailbox_preferences(key TEXT PRIMARY KEY,value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS mailbox_clients(provider TEXT PRIMARY KEY,client_id TEXT NOT NULL,secret TEXT NOT NULL,updated TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS mailboxes(user_id INTEGER PRIMARY KEY REFERENCES users(id),provider TEXT NOT NULL,email TEXT NOT NULL,secret TEXT NOT NULL,version TEXT NOT NULL,updated TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS mailbox_oauth(state_hash TEXT PRIMARY KEY,user_id INTEGER NOT NULL,provider TEXT NOT NULL,verifier TEXT NOT NULL,binding TEXT NOT NULL,expires REAL NOT NULL,used INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS mailbox_previews(id TEXT PRIMARY KEY,user_id INTEGER NOT NULL,payload TEXT NOT NULL,expires REAL NOT NULL,kind TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'draft',created TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS portal_mail_submissions(token TEXT PRIMARY KEY,user_id INTEGER NOT NULL,status TEXT NOT NULL,recipient_count INTEGER NOT NULL,result TEXT NOT NULL,created_ts REAL NOT NULL);
CREATE INDEX IF NOT EXISTS portal_mail_submissions_time ON portal_mail_submissions(created_ts);
CREATE TRIGGER IF NOT EXISTS mailbox_account_deleted AFTER INSERT ON account_deletions BEGIN
DELETE FROM mailboxes WHERE user_id=NEW.user_id;
DELETE FROM mailbox_oauth WHERE user_id=NEW.user_id;
DELETE FROM mailbox_previews WHERE user_id=NEW.user_id;
END;
CREATE TRIGGER IF NOT EXISTS mailbox_owner_retired AFTER INSERT ON retired_owners BEGIN
DELETE FROM mailboxes WHERE user_id IN (SELECT id FROM users WHERE owner_id=NEW.owner_id);
DELETE FROM mailbox_oauth WHERE user_id IN (SELECT id FROM users WHERE owner_id=NEW.owner_id);
DELETE FROM mailbox_previews WHERE user_id IN (SELECT id FROM users WHERE owner_id=NEW.owner_id);
DELETE FROM mail_book WHERE owner_id=NEW.owner_id;
END;

''')
    def cleanup(c):
        c.execute('DELETE FROM portal_mail_submissions WHERE created_ts<?',(time.time()-30*86400,))
        c.execute('DELETE FROM mailbox_oauth WHERE expires<?',(time.time(),));c.execute("DELETE FROM mailbox_previews WHERE expires<? AND status='draft'",(time.time(),));c.execute("UPDATE mailbox_previews SET payload='' WHERE expires<? AND status!='draft'",(time.time(),))
        c.execute("DELETE FROM mailboxes WHERE user_id IN (SELECT user_id FROM account_deletions)")
        c.execute("DELETE FROM mailboxes WHERE user_id IN (SELECT id FROM users WHERE owner_id IN (SELECT owner_id FROM retired_owners))")
    def live():
        if preview:abort(403,description='Postfachverbindungen, private Importe und echter Versand sind in der öffentlichen Vorschau gesperrt.')
    def enabled(c):return True  # Explicit owner-approved shared book for the closed owner circle.
    def active_rows(c,published=True):
        return [dict(r) for r in c.execute("SELECT id,label,units,email,owner_id,crossed,published,note FROM mail_book WHERE (owner_id IS NULL OR owner_id NOT IN (SELECT owner_id FROM retired_owners))"+(' AND published=1' if published else '')+' ORDER BY label,email')]
    def own(c):return c.execute('SELECT * FROM mailboxes WHERE user_id=?',(request.user['id'],)).fetchone()
    def still_authorized(c):
        user=c.execute('SELECT * FROM users WHERE id=?',(request.user['id'],)).fetchone()
        if not user or not user['approved'] or user['password']!=request.user['password'] or c.execute('SELECT user_id FROM account_deletions WHERE user_id=?',(user['id'],)).fetchone() or (user['owner_id'] and c.execute('SELECT owner_id FROM retired_owners WHERE owner_id=?',(user['owner_id'],)).fetchone()):abort(403,description='Zugang während der Anfrage geändert; Vorgang abgebrochen.')
        if app.extensions.get('access_check') and not app.extensions['access_check'](c,user):abort(403,description='Zugang zwischenzeitlich widerrufen.')

    def webde_configuration(c):
        r=c.execute("SELECT value FROM mailbox_preferences WHERE key='webde_mode'").fetchone();mode=r['value'] if r and r['value'] in ['ssl465','starttls587'] else 'ssl465'
        checked=c.execute("SELECT value FROM mailbox_preferences WHERE key='webde_probe'").fetchone()
        try:last=json.loads(checked['value']) if checked else None
        except (ValueError,TypeError):last=None
        return dict(mode=mode,last_check=last)

    @app.post('/api/admin/mailbox/webde/settings')
    @auth(True)
    def webde_settings():
        live();j=request.get_json(silent=True) or {}
        if not isinstance(j,dict) or j.get('mode') not in ['ssl465','starttls587']:abort(400,description='Nur 465/TLS oder 587/STARTTLS erlaubt.')
        with db() as c:
            c.execute("INSERT OR REPLACE INTO mailbox_preferences VALUES('webde_mode',?)",(j['mode'],));audit(c,'webde_mode_selected',j['mode'])
        return jsonify(ok=True,mode=j['mode'],message='Modus für neue Verbindungen gespeichert. Bestehende private Verbindungen behalten ihren geprüften Modus; zum Wechseln neu verbinden.')

    @app.post('/api/admin/mailbox/webde/probe')
    @auth(True)
    def webde_probe():
        live();limited('mailbox-network-probe:'+str(request.user['id']),10,3600)
        j=request.get_json(silent=True) or {}
        if not isinstance(j,dict) or j.get('mode') not in ['ssl465','starttls587']:abort(400,description='Nur feste sichere WEB.DE-Modi erlaubt.')
        result=transport.webde_probe(j['mode']);result['checked_at']=now()
        with db() as c:
            still_authorized(c)
            if c.execute('SELECT role FROM users WHERE id=?',(request.user['id'],)).fetchone()['role']!='admin':abort(403,description='Administrationsrecht zwischenzeitlich widerrufen.')
            c.execute("INSERT OR REPLACE INTO mailbox_preferences VALUES('webde_probe',?)",(json.dumps(result),));audit(c,'webde_network_probe',result['status']+'; '+result['mode'])
        return jsonify(**result)

    def configuration(c):
        out=[]
        public=os.environ.get('PUBLIC_URL','').rstrip('/');good=urlsplit(public).scheme=='https' and bool(urlsplit(public).netloc) and not urlsplit(public).query and not urlsplit(public).fragment
        for provider in ['google','microsoft']:
            r=c.execute('SELECT client_id FROM mailbox_clients WHERE provider=?',(provider,)).fetchone()
            out.append(dict(provider=provider,configured=bool(r and good),setup_reason=('Anbieter-App noch nicht eingerichtet. Administration muss Client-ID und App-Geheimnis hinterlegen.' if not r else 'PUBLIC_URL muss die gültige HTTPS-Adresse dieser Website sein.' if not good else ''),client_id=r['client_id'] if r and request.user['role']=='admin' else '',redirect_uri=public+'/api/mailbox/oauth/'+provider+'/callback' if good else '',public_url_ready=good))
        return out
    @app.get('/api/mailbox')
    @auth()
    def mailbox_state():
        with db() as c:
            cleanup(c);box=own(c);shared=enabled(c);rows=active_rows(c,request.user['role']!='admin') if shared or request.user['role']=='admin' else [];configs=configuration(c)
            if request.user['role']!='admin':rows=[{k:r[k] for k in ['id','label','units','email','crossed']} for r in rows]
            history=[dict(r) for r in c.execute("SELECT id,status,created FROM mailbox_previews WHERE user_id=? AND kind='send' AND status!='draft' ORDER BY created DESC LIMIT 10",(request.user['id'],))]
        with db() as c:webde=webde_configuration(c)
        portal=portal_transport.configuration();portal['allowed']=request.user['role']=='admin'
        if not portal['allowed']:portal.update(ready=False,sender='',reason='Über die zentrale Hauskreis-Adresse darf nur die Administration senden. Bitte eigenes Postfach verbinden.')
        return jsonify(webde=webde if request.user['role']=='admin' else {'mode':webde['mode']},portal=portal,shared=shared,contacts=rows,mailbox=dict(provider=box['provider'],email=box['email']) if box else None,providers=configs,preview=preview,history=history,max_attachment_bytes=MAX_ATTACH)
    @app.post('/api/admin/mailbox/sharing')
    @auth(True)
    def book_sharing():
        live();j=request.get_json(silent=True) or {}
        if not isinstance(j.get('enabled'),bool) or j.get('disclosure_checked') is not True:abort(400,description='Sichtbarkeit und Berechtigung zur Offenlegung ausdrücklich bestätigen.')
        if j['enabled'] is not True:abort(400,description='Das Adressbuch ist für alle freigeschalteten Eigentümer geöffnet. Einzelne falsche/veraltete Kontakte administrativ korrigieren oder entfernen.')
        with db() as c:c.execute("INSERT OR REPLACE INTO mailbox_preferences VALUES('shared',?)",('1' if j['enabled'] else '0',));audit(c,'mail_book_sharing_changed',str(j['enabled']))
        return jsonify(ok=True)
    def normalize_contact(j):
        label=j.get('label','');units=j.get('units','');note=j.get('note',j.get('review_note',''))
        try:email=email_value(j.get('email',''))
        except ValueError:abort(400,description='Ungültige Kontaktadresse in der Prüfliste.')
        if not isinstance(label,str) or not label.strip() or len(label)>300 or not isinstance(units,str) or len(units)>300 or not isinstance(note,str) or len(note)>2000 or not email:abort(400,description='Name, gültige E-Mail und nachvollziehbare Zuordnung erforderlich.')
        return dict(label=label.strip(),units=units.strip(),email=email,crossed=j.get('crossed') in [True,'ja','1'],note=note.strip())
    def save_contact(c,j):
        ids=set(re.findall(r'254/\d{3}',j['units']));owner=None
        if ids:
            matches=[o['id'] for o in c.execute('SELECT id,units FROM owners WHERE id NOT IN (SELECT owner_id FROM retired_owners)') if ids==set(re.findall(r'254/\d{3}',o['units']))]
            if len(matches)==1:owner=matches[0]
        c.execute('INSERT INTO mail_book(label,units,email,owner_id,crossed,published,note,updated) VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(label,email) DO UPDATE SET units=excluded.units,owner_id=excluded.owner_id,crossed=excluded.crossed,published=excluded.published,note=excluded.note,updated=excluded.updated',(j['label'],j['units'],j['email'],owner,int(j['crossed']),1,j['note'],now()))
    @app.post('/api/admin/mailbox/contacts/preview')
    @auth(True)
    def book_import_preview():
        live();f=request.files.get('file');items=[]
        if f:
            raw=f.read(1024*1024+1)
            if len(raw)>1024*1024:abort(400)
            try:items=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig')),delimiter=';'))
            except Exception:abort(400,description='Bitte UTF-8-CSV mit Semikolon verwenden, keine PDF.')
        else:
            j=request.get_json(silent=True) or {}
            if j.get('existing_contacts') is True:
                with db() as c:items=[dict(label=r['label'],units=r['units'],email=r['email']) for r in c.execute("SELECT label,units,email FROM owners WHERE email!='' AND id NOT IN (SELECT owner_id FROM retired_owners)")]
            elif isinstance(j.get('rows'),list):items=j['rows']
        if not 1<=len(items)<=300:abort(400,description='Bitte 1–300 Kontaktadressen prüfen.')
        rows=[normalize_contact(x) for x in items];seen=set();rows=[r for r in rows if not ((r['label'],r['email'].lower()) in seen or seen.add((r['label'],r['email'].lower())))];token=secrets.token_urlsafe(32)
        with db() as c:cleanup(c);c.execute('INSERT INTO mailbox_previews(id,user_id,payload,expires,kind,created) VALUES(?,?,?,?,?,?)',(token,request.user['id'],enc(rows),time.time()+1800,'import',now()))
        return jsonify(id=token,rows=rows,crossed=sum(x['crossed'] for x in rows))
    @app.post('/api/admin/mailbox/contacts/commit')
    @auth(True)
    def book_import_commit():
        live();j=request.get_json(silent=True) or {}
        if j.get('confirm') is not True:abort(400)
        with db() as c:
            c.execute('BEGIN IMMEDIATE');r=c.execute("SELECT * FROM mailbox_previews WHERE id=? AND user_id=? AND kind='import' AND status='draft' AND expires>?",(j.get('id'),request.user['id'],time.time())).fetchone()
            if not r:abort(400,description='Importvorschau fehlt, abgelaufen oder bereits übernommen.')
            rows=dec(r['payload'])
            if any(x['crossed'] for x in rows) and j.get('include_crossed') is not True:abort(400,description='Gestrichene Quelladressen ausdrücklich gesondert bestätigen.')
            for item in rows:save_contact(c,item)
            c.execute("UPDATE mailbox_previews SET status='accepted',payload='' WHERE id=?",(r['id'],));audit(c,'mail_book_imported',f'{len(rows)} Adressen; gesonderte Prüfung gestrichener Quellangaben; keine Konten oder Zugangsänderungen')
        return jsonify(ok=True,count=len(rows))
    @app.post('/api/admin/mailbox/contacts/<int:cid>/edit')
    @auth(True)
    def book_edit(cid):
        live();j=request.get_json(silent=True) or {}
        if j.get('confirm') is not True:abort(400)
        item=normalize_contact(j)
        if item['crossed'] and j.get('include_crossed') is not True:abort(400,description='Gestrichene Adresse gesondert bestätigen.')
        with db() as c:
            c.execute('BEGIN IMMEDIATE')
            if not c.execute('SELECT id FROM mail_book WHERE id=?',(cid,)).fetchone():abort(404)
            if c.execute('SELECT id FROM mail_book WHERE label=? AND email=? COLLATE NOCASE AND id!=?',(item['label'],item['email'],cid)).fetchone():abort(409,description='Diese Adresse ist bei der Partei schon vorhanden.')
            c.execute('DELETE FROM mail_book WHERE id=?',(cid,));save_contact(c,item);audit(c,'mail_book_contact_corrected',str(cid))
        return jsonify(ok=True)
    @app.post('/api/admin/mailbox/contacts/<int:cid>/delete')
    @auth(True)
    def book_delete(cid):
        if (request.get_json(silent=True) or {}).get('confirm') is not True:abort(400)
        with db() as c:c.execute('DELETE FROM mail_book WHERE id=?',(cid,));audit(c,'mail_book_contact_deleted',str(cid))
        return jsonify(ok=True)
    @app.post('/api/admin/mailbox/providers/<provider>')
    @auth(True)
    def provider_config(provider):
        live()
        if provider not in transport.PROVIDERS:abort(404)
        j=request.get_json(silent=True) or {};client=j.get('client_id','');secret=j.get('client_secret','')
        if not isinstance(client,str) or not 5<=len(client)<=300 or not isinstance(secret,str) or not 5<=len(secret)<=2000 or any(ord(x)<32 for x in client+secret):abort(400,description='Gültige Anbieter-App-ID und App-Geheimnis erforderlich. Keine persönlichen Postfachpasswörter hier eingeben.')
        with db() as c:
            c.execute('INSERT OR REPLACE INTO mailbox_clients VALUES(?,?,?,?)',(provider,client,enc(secret),now()));c.execute('DELETE FROM mailbox_oauth WHERE provider=?',(provider,));audit(c,'mailbox_provider_configured',provider)
        return jsonify(ok=True)
    @app.post('/api/mailbox/oauth/<provider>/start')
    @auth()
    def oauth_start(provider):
        live()
        if provider not in transport.PROVIDERS:abort(404)
        limited('mailbox-connect:'+str(request.user['id']),10,3600)
        with db() as c:
            cleanup(c);config=c.execute('SELECT * FROM mailbox_clients WHERE provider=?',(provider,)).fetchone();cfg=next(x for x in configuration(c) if x['provider']==provider)
            if not config or not cfg['configured']:abort(409,description='Anbieterfreigabe noch nicht eingerichtet. Administration muss die Portal-App zuerst beim Anbieter registrieren.')
            state=secrets.token_urlsafe(40);verifier=secrets.token_urlsafe(64);session.setdefault('mailbox_binding',secrets.token_urlsafe(32));binding=hashlib.sha256(session['mailbox_binding'].encode()).hexdigest()
            c.execute('INSERT INTO mailbox_oauth VALUES(?,?,?,?,?,?,0)',(hashlib.sha256(state.encode()).hexdigest(),request.user['id'],provider,enc(verifier),binding,time.time()+600))
        params=dict(client_id=config['client_id'],redirect_uri=cfg['redirect_uri'],response_type='code',scope=transport.PROVIDERS[provider]['scope'],state=state,code_challenge=base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip('='),code_challenge_method='S256',prompt='consent')
        if provider=='google':params.update(access_type='offline',include_granted_scopes='true')
        return jsonify(url=transport.PROVIDERS[provider]['authorize']+'?'+urlencode(params))
    @app.get('/api/mailbox/oauth/<provider>/callback')
    @auth()
    def oauth_callback(provider):
        live()
        if provider not in transport.PROVIDERS:abort(404)
        state=request.args.get('state','');code=request.args.get('code','')
        with db() as c:
            c.execute('BEGIN IMMEDIATE');r=c.execute('SELECT * FROM mailbox_oauth WHERE state_hash=? AND provider=? AND user_id=? AND used=0 AND expires>?',(hashlib.sha256(state.encode()).hexdigest(),provider,request.user['id'],time.time())).fetchone();binding=hashlib.sha256(session.get('mailbox_binding','').encode()).hexdigest()
            if not r or not hmac.compare_digest(r['binding'],binding):abort(400,description='Anbieterfreigabe ungültig oder anderer Browser. Verbindung neu starten.')
            c.execute('UPDATE mailbox_oauth SET used=1 WHERE state_hash=?',(r['state_hash'],));config=c.execute('SELECT * FROM mailbox_clients WHERE provider=?',(provider,)).fetchone();cfg=next(x for x in configuration(c) if x['provider']==provider)
        if not code or request.args.get('error'):return redirect('/?mailbox=cancelled')
        try:
            tokens=transport.token_request(provider,dict(grant_type='authorization_code',code=code,client_id=config['client_id'],client_secret=dec(config['secret']),redirect_uri=cfg['redirect_uri'],code_verifier=dec(r['verifier'])))
            address=email_value(transport.identity(provider,tokens['access_token']))
            if not address or not tokens.get('refresh_token'):raise transport.ProviderError('Dauerhafte Freigabe fehlt; Anbieterfreigabe erneut bestätigen.')
            tokens['expires_at']=time.time()+max(0,int(tokens.get('expires_in',3600)))-90
        except (transport.ProviderError,ValueError,TypeError):return redirect('/?mailbox=failed')
        with db() as c:
            c.execute('BEGIN IMMEDIATE');still_authorized(c)
            current=c.execute('SELECT * FROM mailbox_clients WHERE provider=?',(provider,)).fetchone()
            if not c.execute('SELECT state_hash FROM mailbox_oauth WHERE state_hash=? AND used=1',(r['state_hash'],)).fetchone() or not current or current['secret']!=config['secret'] or current['client_id']!=config['client_id']:abort(409,description='Verbindung getrennt oder Anbieter geändert; bitte neu starten.')
            c.execute('INSERT OR REPLACE INTO mailboxes VALUES(?,?,?,?,?,?)',(request.user['id'],provider,address,enc(tokens),secrets.token_urlsafe(24),now()));audit(c,'personal_mailbox_connected',provider)
        return redirect('/?mailbox=connected')
    @app.post('/api/mailbox/webde')
    @auth()
    def webde_connect():
        live();limited('mailbox-connect:'+str(request.user['id']),10,3600);j=request.get_json(silent=True) or {}
        if not isinstance(j,dict):abort(400,description='Gültige Verbindungsangaben erforderlich.')
        try:address=email_value(j.get('email',''))
        except ValueError:abort(400)
        password=j.get('app_password','')
        if not address.lower().endswith('@web.de') or not isinstance(password,str) or not 8<=len(password)<=256 or j.get('consent') is not True:abort(400,description='WEB.DE-Adresse, Anwendungspasswort und bewusste Verbindungsfreigabe erforderlich.')
        with db() as c:mode=webde_configuration(c)['mode']
        try:
            if mode=='ssl465':transport.webde_check(address,password)
            else:transport.webde_check(address,password,mode)
        except transport.ProviderError as e:abort(400,description=str(e))
        with db() as c:
            c.execute('BEGIN IMMEDIATE');still_authorized(c)
            c.execute('INSERT OR REPLACE INTO mailboxes VALUES(?,?,?,?,?,?)',(request.user['id'],'webde',address,enc({'app_password':password,'smtp_mode':mode}),secrets.token_urlsafe(24),now()));audit(c,'personal_mailbox_connected','webde')
        return jsonify(ok=True)
    @app.post('/api/mailbox/disconnect')
    @auth()
    def mailbox_disconnect():
        if (request.get_json(silent=True) or {}).get('confirm') is not True:abort(400)
        with db() as c:c.execute('DELETE FROM mailboxes WHERE user_id=?',(request.user['id'],));c.execute('DELETE FROM mailbox_oauth WHERE user_id=?',(request.user['id'],));c.execute("DELETE FROM mailbox_previews WHERE user_id=? AND kind='send' AND status='draft'",(request.user['id'],));audit(c,'personal_mailbox_disconnected','Eigene Verbindung lokal entfernt; Anbieterfreigabe separat widerrufbar')
        return jsonify(ok=True)
    def attachments():
        files=request.files.getlist('files');out=[];total=0
        if len(files)>10:abort(400,description='Höchstens 10 Anhänge.')
        allowed={'.pdf':'application/pdf','.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.txt':'text/plain','.docx':'application/vnd.openxmlformats-officedocument.wordprocessingml.document','.xlsx':'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'}
        for f in files:
            name=(f.filename or '').strip();ext=Path(name).suffix.lower()
            if not 1<=len(name)<=180 or any(x in name for x in '/\\\r\n') or any(ord(x)<32 for x in name) or ext not in allowed:abort(400,description='Nur PDF, PNG/JPG, TXT, DOCX oder XLSX mit sicherem Dateinamen anhängen.')
            content=f.read(MAX_ATTACH+1);total+=len(content)
            if not content or total>MAX_ATTACH:abort(400,description='Anhänge zusammen höchstens 2,5 MB; leere Dateien nicht zulässig.')
            valid=True
            if ext=='.pdf':valid=content.startswith(b'%PDF-')
            elif ext=='.png':valid=content.startswith(b'\x89PNG\r\n\x1a\n')
            elif ext in ['.jpg','.jpeg']:valid=content.startswith(b'\xff\xd8\xff')
            elif ext=='.txt':
                try:content.decode('utf-8');valid=b'\x00' not in content
                except UnicodeError:valid=False
            elif ext in ['.docx','.xlsx']:
                try:
                    with zipfile.ZipFile(io.BytesIO(content)) as z:valid='[Content_Types].xml' in z.namelist() and any(n.startswith('word/' if ext=='.docx' else 'xl/') for n in z.namelist()) and not any(n.lower().endswith('vbaproject.bin') for n in z.namelist())
                except Exception:valid=False
            if not valid:abort(400,description='Dateiinhalt passt nicht zum erlaubten Dateityp. Keine Schadsoftwareprüfung durch das Portal.')
            out.append(dict(name=name,mime=allowed[ext],size=len(content),content=base64.b64encode(content).decode()))
        return out
    @app.post('/api/mailbox/preview')
    @auth()
    def send_preview():
        live();limited('mailbox-preview:'+str(request.user['id']),30,3600)
        mode=request.form.get('delivery_mode','personal')
        if mode=='portal' and request.user['role']!='admin':abort(403,description='Portalversand ist nur für die Administration erlaubt. Bitte eigenes Postfach verwenden.')
        if mode not in ['portal','personal']:abort(400,description='Unbekannter Versandweg.')
        subject=request.form.get('subject','').strip();body=request.form.get('body','').strip()
        try:ids=json.loads(request.form.get('recipients','[]'))
        except ValueError:abort(400)
        if not isinstance(ids,list) or not 1<=len(ids)<=100 or any(type(i)!=int for i in ids) or not 1<=len(subject)<=180 or any(x in subject for x in '\r\n') or not 1<=len(body)<=20000:abort(400,description='Empfänger, Betreff und Nachricht prüfen.')
        with db() as c:
            cleanup(c)
            if not enabled(c):abort(403,description='Gemeinsames Adressbuch noch nicht freigegeben.')
            box=own(c)
            if mode=='personal' and not box:abort(409,description='Zuerst eigenes Postfach verbinden oder Portalversand wählen.')
            if mode=='portal' and not portal_transport.configuration()['ready']:abort(409,description=portal_transport.configuration()['reason'])
            contacts={x['id']:x for x in active_rows(c)}
            if any(i not in contacts for i in ids):abort(400,description='Empfänger nicht mehr freigegeben. Auswahl aktualisieren.')
            selected=[];seen=set()
            for i in ids:
                row=contacts[i]
                if row['email'].lower() not in seen:seen.add(row['email'].lower());selected.append({k:row[k] for k in ['id','label','email']})
        reply_to=''
        if mode=='portal':
            with db() as c:
                offline=c.execute('SELECT 1 FROM offline_owners WHERE user_id=?',(request.user['id'],)).fetchone()
            if not offline:
                try:reply_to=email_value(request.user['email'])
                except ValueError:pass
            cfg=portal_transport.configuration();sender=cfg['sender']
            author=' '.join(str(request.user['name']).split())[:200]
            subject='[Hauskreis · Eigentümernachricht] '+subject
            body='Nachricht von Eigentümerkonto: '+author+'\n'+('Antworten an: '+reply_to if reply_to else 'Keine persönliche Antwortadresse hinterlegt; Antworten gehen an die Portaladresse.')+'\nVersendet über das Eigentümerportal. Keine offizielle Mitteilung der Verwaltung.\n\n'+body
        else:sender=box['email']
        payload=dict(subject=subject,body=body,recipients=selected,attachments=attachments(),from_email=sender,mailbox_version=box['version'] if mode=='personal' else '',delivery_mode=mode,reply_to=reply_to,portal_version=portal_transport.fingerprint() if mode=='portal' else '',message_id='<'+secrets.token_hex(20)+'@hauskreis24.local>');token=secrets.token_urlsafe(32)
        with db() as c:c.execute('INSERT INTO mailbox_previews(id,user_id,payload,expires,kind,created) VALUES(?,?,?,?,?,?)',(token,request.user['id'],enc(payload),time.time()+1800,'send',now()))
        return jsonify(id=token,subject=subject,body=body,recipients=selected,from_email=sender,delivery_mode=mode,reply_to=reply_to,attachments=[{k:f[k] for k in ['name','size']} for f in payload['attachments']])

    def portal_response(result):
        status=result['status'];message=(f"Vom Maildienst für {result['accepted']} ausgewählte Empfänger angenommen; keine Zustellbestätigung." if status=='accepted' else f"Versandstatus: {status}. Angenommen: {result['accepted']}, abgelehnt: {result['rejected']}, unklar/nicht mehr versucht: {result['unknown']}. Administration soll den Anbieterstatus prüfen; nicht unbesehen erneut senden.")
        return jsonify(ok=status=='accepted',**result,message=message)

    def portal_confirm(token):
        if request.user['role']!='admin':abort(403,description='Portalversand ist nur für die Administration erlaubt, auch für ältere Vorschauen.')
        with db() as c:
            c.execute('BEGIN IMMEDIATE');r=c.execute("SELECT * FROM mailbox_previews WHERE id=? AND user_id=? AND kind='send'",(token,request.user['id'])).fetchone()
            if not r:abort(404)
            prior=c.execute('SELECT result FROM portal_mail_submissions WHERE token=? AND user_id=?',(token,request.user['id'])).fetchone()
            if prior:return portal_response(json.loads(prior['result']))
            if r['status']!='draft':abort(409,description='Auftrag bereits bearbeitet. Nicht erneut senden.')
            if r['expires']<time.time():abort(400,description='Vorschau abgelaufen; neu prüfen.')
            still_authorized(c)
            if request.user['role']!='admin':abort(403)
            payload=dec(r['payload']);cfg=portal_transport.configuration()
            if payload.get('delivery_mode')!='portal' or not cfg['ready'] or payload.get('portal_version')!=portal_transport.fingerprint():abort(409,description='Portalversand seit der Vorschau geändert oder nicht bereit. Neu prüfen.')
            offline=c.execute('SELECT 1 FROM offline_owners WHERE user_id=?',(request.user['id'],)).fetchone()
            current_reply=''
            if not offline:
                try:current_reply=email_value(request.user['email'])
                except ValueError:pass
            if payload.get('reply_to','')!=current_reply:abort(409,description='Antwortadresse seit Vorschau geändert. Neu prüfen.')
            current={x['id']:x for x in active_rows(c)}
            if any(x['id'] not in current or current[x['id']]['email'].lower()!=x['email'].lower() for x in payload['recipients']):abort(409,description='Empfänger seit Vorschau geändert. Neu prüfen.')
            count=len(payload['recipients']);t=time.time();uid=request.user['id']
            day=c.execute('SELECT count(*) AS n,COALESCE(sum(recipient_count),0) AS recipients FROM portal_mail_submissions WHERE created_ts>?',(t-86400,)).fetchone()
            hour=c.execute('SELECT count(*) FROM portal_mail_submissions WHERE created_ts>?',(t-3600,)).fetchone()[0]
            own_day=c.execute('SELECT count(*) FROM portal_mail_submissions WHERE user_id=? AND created_ts>?',(uid,t-86400)).fetchone()[0]
            own_hour=c.execute('SELECT count(*) FROM portal_mail_submissions WHERE user_id=? AND created_ts>?',(uid,t-3600)).fetchone()[0]
            if own_hour>=5 or own_day>=20 or hour>=30 or day['n']>=100 or day['recipients']+count>3000:abort(429,description='Portal-Versandlimit erreicht. Später versuchen oder Administration kontaktieren. Anbieterlimits gelten zusätzlich.')
            pending=dict(status='sending',accepted=0,rejected=0,unknown=count,total=count)
            c.execute('INSERT INTO portal_mail_submissions VALUES(?,?,?,?,?,?)',(token,uid,'sending',count,json.dumps(pending),t))
            c.execute("UPDATE mailbox_previews SET status='sending' WHERE id=?",(token,))
        try:result=portal_transport.send(payload)
        except Exception:result=dict(status='unknown',accepted=0,rejected=0,unknown=count,total=count)
        with db() as c:
            c.execute('UPDATE portal_mail_submissions SET status=?,result=? WHERE token=?',(result['status'],json.dumps(result),token))
            c.execute("UPDATE mailbox_previews SET status=?,payload='' WHERE id=?",(result['status'],token))
            audit(c,'portal_mail_submission',f"{result['status']}; {count} Empfänger; angenommen {result['accepted']}; abgelehnt {result['rejected']}; unklar {result['unknown']}; Auftrag {token}")
        return portal_response(result)

    @app.post('/api/mailbox/send/<token>')
    @auth()
    def send_confirm(token):
        live()
        if (request.get_json(silent=True) or {}).get('confirm') is not True:abort(400)
        with db() as c:
            probe=c.execute("SELECT payload,status FROM mailbox_previews WHERE id=? AND user_id=? AND kind='send'",(token,request.user['id'])).fetchone()
            prior=c.execute('SELECT result FROM portal_mail_submissions WHERE token=? AND user_id=?',(token,request.user['id'])).fetchone()
            is_portal=bool(prior or (probe and probe['status']=='draft' and dec(probe['payload']).get('delivery_mode')=='portal'))
        if is_portal:return portal_confirm(token)
        limited('personal-mail:'+str(request.user['id']),10,3600)
        with db() as c:
            c.execute('BEGIN IMMEDIATE');r=c.execute("SELECT * FROM mailbox_previews WHERE id=? AND user_id=? AND kind='send'",(token,request.user['id'])).fetchone()
            if not r:abort(404)
            if r['status']!='draft':return jsonify(ok=False,status=r['status'],message='Auftrag bereits verarbeitet oder Status unklar. Nicht automatisch erneut gesendet.')
            if r['expires']<time.time():abort(400,description='Vorschau abgelaufen; neu prüfen.')
            box=own(c)
            if not box or not enabled(c):abort(409,description='Postfach oder Adressbuch nicht mehr freigegeben.')
            payload=dec(r['payload']);current={x['id']:x for x in active_rows(c)}
            if box['version']!=payload['mailbox_version'] or any(x['id'] not in current or current[x['id']]['email'].lower()!=x['email'].lower() for x in payload['recipients']):abort(409,description='Postfach oder Empfänger seit Vorschau geändert. Neu prüfen.')
            still_authorized(c)
            credentials=dec(box['secret']);config=c.execute('SELECT * FROM mailbox_clients WHERE provider=?',(box['provider'],)).fetchone()
            c.execute("UPDATE mailbox_previews SET status='sending' WHERE id=?",(token,))
        try:
            if box['provider']=='webde':credential=credentials if credentials.get('smtp_mode')=='starttls587' else credentials['app_password']
            else:
                if credentials.get('expires_at',0)<=time.time():
                    fresh=transport.token_request(box['provider'],dict(grant_type='refresh_token',refresh_token=credentials['refresh_token'],client_id=config['client_id'],client_secret=dec(config['secret'])))
                    credentials.update(fresh);credentials['expires_at']=time.time()+int(fresh.get('expires_in',3600))-90
                    with db() as c:c.execute('UPDATE mailboxes SET secret=? WHERE user_id=? AND version=?',(enc(credentials),request.user['id'],box['version']))
                credential=credentials['access_token']
            transport.send(box['provider'],box['email'],credential,payload);status='accepted'
        except Exception:status='unknown'
        with db() as c:c.execute("UPDATE mailbox_previews SET status=?,payload='' WHERE id=?",(status,token));audit(c,'personal_mail_submission',f'{status}; {len(payload["recipients"])} Empfänger; keine Betreff-/Nachrichten-/Geheimnisinhalte im Protokoll')
        return jsonify(ok=status=='accepted',status=status,message='Vom Anbieter angenommen; keine Zustellbestätigung.' if status=='accepted' else 'Versandstatus unklar. Im eigenen Postfach prüfen, nicht unbesehen erneut senden.')
