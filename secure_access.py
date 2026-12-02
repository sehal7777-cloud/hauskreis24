"""Produktiver Einladungsschutz, E-Mail-OTP und widerrufbare Serversitzungen.
Keine OTPs/Passwörter in Protokollen; im Vorschaubetrieb kein Versand.
"""
import os,secrets,hashlib,hmac,time,sqlite3,ssl,smtplib
from email.message import EmailMessage
from urllib.parse import urlsplit
from flask import request,session,jsonify,abort
from werkzeug.security import generate_password_hash,check_password_hash
from contacts_module import email_value


def send_security_mail(email,subject,text):
    from mail_transport import send_text
    send_text(email,subject,text)


def install_secure_access(app,db,auth,audit,now,preview):
    with db() as c:c.executescript('''
CREATE TABLE IF NOT EXISTS owner_access(owner_id INTEGER PRIMARY KEY REFERENCES owners(id),email TEXT NOT NULL UNIQUE COLLATE NOCASE,active INTEGER NOT NULL DEFAULT 1,checked_by INTEGER NOT NULL,checked_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS access_otps(id TEXT PRIMARY KEY,purpose TEXT NOT NULL,email TEXT NOT NULL,owner_id INTEGER,user_id INTEGER,payload TEXT NOT NULL DEFAULT '{}',code_hash TEXT NOT NULL,binding TEXT NOT NULL,expires REAL NOT NULL,attempts INTEGER NOT NULL DEFAULT 0,used INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS access_sessions(id_hash TEXT PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id),created REAL NOT NULL,last_seen REAL NOT NULL,expires REAL NOT NULL);
CREATE TABLE IF NOT EXISTS access_limits(key TEXT PRIMARY KEY,count INTEGER NOT NULL,until REAL NOT NULL);
CREATE TABLE IF NOT EXISTS management_access(email TEXT PRIMARY KEY COLLATE NOCASE,name TEXT NOT NULL,active INTEGER NOT NULL DEFAULT 1,checked_by INTEGER NOT NULL,checked_at TEXT NOT NULL,expires REAL NOT NULL);
''')
    secret=app.secret_key.encode() if isinstance(app.secret_key,str) else app.secret_key
    def digest(value):return hmac.new(secret,value.encode(),hashlib.sha256).hexdigest()
    def throttle(key,count,seconds):
        with db() as c:
            c.execute('BEGIN IMMEDIATE');t=time.time();key=digest(key);r=c.execute('SELECT * FROM access_limits WHERE key=?',(key,)).fetchone()
            n=r['count']+1 if r and r['until']>t else 1;until=r['until'] if r and r['until']>t else t+seconds
            c.execute('INSERT OR REPLACE INTO access_limits VALUES(?,?,?)',(key,n,until))
        if n>count:abort(429,description='Zu viele Versuche. Bitte später erneut versuchen.')
    def address():
        try:return email_value((request.get_json(silent=True) or {}).get('email','')).lower()
        except ValueError:abort(400,description='Bitte gültige E-Mail-Adresse eingeben.')
    def limits(email,purpose):
        throttle(purpose+':account:'+email,5,900);throttle(purpose+':ip:'+str(request.remote_addr),25,900)
    def binding():
        session.setdefault('otp_binding',secrets.token_urlsafe(32));return digest(session['otp_binding'])
    def issue(purpose,email,owner_id=None,user_id=None,payload=None,real=True):
        import json
        challenge=secrets.token_urlsafe(32);code=f'{secrets.randbelow(100000000):08d}';b=binding();t=time.time()
        with db() as c:
            c.execute('DELETE FROM access_otps WHERE expires<?',(t-86400,));c.execute('DELETE FROM access_sessions WHERE expires<?',(t,))
            c.execute('UPDATE access_otps SET used=1 WHERE email=? AND purpose=?',(email,purpose))
            c.execute('INSERT INTO access_otps(id,purpose,email,owner_id,user_id,payload,code_hash,binding,expires) VALUES(?,?,?,?,?,?,?,?,?)',(challenge,purpose,email,owner_id,user_id,json.dumps(payload or {}),digest(challenge+':'+code),b,t+600))
        if real:
            try:send_security_mail(email,'Hauskreis 24 · Sicherheitscode',f'Ihr einmaliger Sicherheitscode lautet: {code}\n\nGültig für 10 Minuten, maximal 5 Versuche. Nicht weitergeben. Falls Sie die Anmeldung oder Kontoaktivierung nicht angefordert haben, ignorieren Sie diese Nachricht und informieren Sie die Eigentümer-Administration.')
            except Exception:
                with db() as c:c.execute('UPDATE access_otps SET used=1 WHERE id=?',(challenge,))
                return jsonify(error='Sicherheits-E-Mail momentan nicht verfügbar. Bitte Administration kontaktieren.'),503
        return jsonify(challenge=challenge,otp_required=True,message='Falls die Adresse für diesen Zugang berechtigt ist, wurde ein Sicherheitscode gesendet. Bitte innerhalb von 10 Minuten eingeben.')
    from offline_access import install_offline_access
    install_offline_access(app,db,auth,audit,now,preview,digest,throttle)
    def allowed(c,u):
        if u['role']!='member':return u['role'] in ['admin','management']
        return bool(app.extensions['offline_allowed'](c,u) or (u['owner_id'] and c.execute('SELECT owner_id FROM owner_access WHERE owner_id=? AND lower(email)=? AND active=1',(u['owner_id'],u['email'].lower())).fetchone()))
    def access_check(c,u):
        if preview:return True
        if not allowed(c,u):return False
        sid=session.get('access_sid','');r=c.execute('SELECT * FROM access_sessions WHERE id_hash=? AND user_id=?',(digest(sid),u['id'])).fetchone();t=time.time()
        if not r or r['expires']<t or r['last_seen']<t-1800:return False
        c.execute('UPDATE access_sessions SET last_seen=? WHERE id_hash=?',(t,digest(sid)));return True
    app.extensions['access_check']=access_check
    app.extensions['legacy_auth']={k:app.view_functions[k] for k in ['register','login','forgot','logout']}

    @app.post('/api/admin/access/management')
    @auth(True)
    def authorize_management():
        if preview:abort(403,description='Echte Freigaben sind in der öffentlichen Vorschau gesperrt.')
        j=request.get_json(silent=True) or {};email=address();name=j.get('name','')
        if not isinstance(name,str) or not 1<=len(name.strip())<=200 or any(ord(ch)<32 for ch in name):abort(400,description='Bitte einen gültigen Namen der Hausverwaltung angeben.')
        if j.get('identity_checked') is not True or not email:abort(400,description='Verwaltungsberechtigung und Kontrolle über das Postfach außerhalb der App prüfen und bestätigen.')
        with db() as c:
            c.execute('BEGIN IMMEDIATE')
            if c.execute('SELECT id FROM users WHERE lower(email)=?',(email,)).fetchone():abort(409,description='Diese E-Mail gehört bereits zu einem Konto. Nichts wurde ersetzt. Bestehenden Admin-/Eigentümerzugang behalten und eine separate geprüfte Adresse für die Hausverwaltung verwenden. Bei bestehendem Verwaltungskonto direkt anmelden.')
            if c.execute('SELECT owner_id FROM owner_access WHERE lower(email)=? AND active=1',(email,)).fetchone():abort(409,description='Diese Adresse ist bereits für einen Eigentümerzugang freigegeben. Bitte eine separate geprüfte Adresse verwenden.')
            expires=time.time()+7*86400
            c.execute('INSERT INTO management_access VALUES(?,?,1,?,?,?) ON CONFLICT(email) DO UPDATE SET name=excluded.name,active=1,checked_by=excluded.checked_by,checked_at=excluded.checked_at,expires=excluded.expires',(email,name.strip(),request.user['id'],now(),expires))
            c.execute("UPDATE access_otps SET used=1,payload='{}' WHERE lower(email)=? AND purpose='management_register'",(email,))
            audit(c,'management_access_authorized','Hausverwaltungs-Aktivierung für 7 Tage freigegeben; keine bestehende Rolle geändert; kein Passwort gesetzt')
        return jsonify(ok=True,expires=expires,message='Hausverwaltungszugang für 7 Tage zur Aktivierung freigegeben. Noch kein Konto und kein Passwort erstellt; keine E-Mail versendet.')

    @app.post('/api/admin/access/management/revoke')
    @auth(True)
    def revoke_management_invitation():
        if preview:abort(403)
        j=request.get_json(silent=True) or {};email=address()
        if j.get('confirm') is not True or not email:abort(400,description='Rücknahme ausdrücklich bestätigen.')
        with db() as c:
            c.execute('BEGIN IMMEDIATE')
            if c.execute('SELECT id FROM users WHERE lower(email)=?',(email,)).fetchone():abort(409,description='Konto bereits vorhanden. Bestehendes Konto über die Kontenverwaltung sperren.')
            c.execute('UPDATE management_access SET active=0 WHERE lower(email)=?',(email,))
            c.execute("UPDATE access_otps SET used=1,payload='{}' WHERE lower(email)=? AND purpose='management_register'",(email,));audit(c,'management_invitation_revoked','Noch nicht aktivierte Hausverwaltungsfreigabe zurückgenommen')
        return jsonify(ok=True)

    @app.post('/api/admin/access/owners/<int:oid>')
    @auth(True)
    def authorize_owner(oid):
        if preview:abort(403)
        j=request.get_json(silent=True) or {};email=address()
        if j.get('identity_checked') is not True or not email:abort(400,description='Eigentümeridentität und E-Mail außerhalb der App prüfen und ausdrücklich bestätigen.')
        with db() as c:
            c.execute('BEGIN IMMEDIATE')
            if c.execute('SELECT email FROM management_access WHERE lower(email)=? AND active=1 AND expires>?',(email,time.time())).fetchone():abort(409,description='Adresse bereits für eine Hausverwaltung freigegeben. Bitte eine separate Eigentümeradresse verwenden.')
            if not c.execute('SELECT id FROM owners WHERE id=? AND id NOT IN (SELECT owner_id FROM retired_owners)',(oid,)).fetchone():abort(404)
            if c.execute('SELECT owner_id FROM owner_access WHERE lower(email)=? AND owner_id!=?',(email,oid)).fetchone():abort(400,description='E-Mail ist bereits einer anderen Eigentümerpartei zugeordnet. Gemeinsamkeit zuerst prüfen.')
            if c.execute('SELECT id FROM users WHERE lower(email)=? AND (owner_id IS NULL OR owner_id!=?)',(email,oid)).fetchone():abort(400,description='Adresse gehört bereits zu einem anderen Konto.')
            c.execute('INSERT INTO owner_access VALUES(?,?,1,?,?) ON CONFLICT(owner_id) DO UPDATE SET email=excluded.email,active=1,checked_by=excluded.checked_by,checked_at=excluded.checked_at',(oid,email,request.user['id'],now()))
            c.execute('UPDATE offline_owners SET active=0 WHERE owner_id=?',(oid,));c.execute('UPDATE offline_invites SET used=1 WHERE owner_id=?',(oid,));c.execute('DELETE FROM access_sessions WHERE user_id IN (SELECT id FROM users WHERE owner_id=?)',(oid,))
            c.execute('UPDATE owners SET email=? WHERE id=?',(email,oid));audit(c,'owner_access_authorized',f'Partei {oid}; Identität und E-Mail manuell bestätigt')
        return jsonify(ok=True,message='Adresse zugelassen. Die Person kann ihr Konto selbst mit Einmalcode aktivieren. Keine Stimme automatisch freigegeben.')

    @app.post('/api/admin/access/owners/<int:oid>/revoke')
    @auth(True)
    def revoke_owner(oid):
        with db() as c:
            c.execute('UPDATE offline_owners SET active=0 WHERE owner_id=?',(oid,));c.execute('UPDATE offline_invites SET used=1 WHERE owner_id=?',(oid,));c.execute('UPDATE owner_access SET active=0 WHERE owner_id=?',(oid,));c.execute('DELETE FROM access_sessions WHERE user_id IN (SELECT id FROM users WHERE owner_id=?)',(oid,));c.execute('UPDATE access_otps SET used=1 WHERE owner_id=?',(oid,));audit(c,'owner_access_revoked',f'Partei {oid}')
        return jsonify(ok=True)

    @app.get('/api/admin/access')
    @auth(True)
    def list_access():
        with db() as c:return jsonify(owners=[dict(r) for r in c.execute('SELECT o.id,o.label,o.house,o.units,o.email,MAX(COALESCE(a.active,0),COALESCE(f.active,0)) AS active,a.checked_at,f.login_name,f.user_id AS offline_user_id FROM owners o LEFT JOIN owner_access a ON a.owner_id=o.id LEFT JOIN offline_owners f ON f.owner_id=o.id WHERE o.id NOT IN (SELECT owner_id FROM retired_owners) ORDER BY o.id')],accounts=[dict(r) for r in c.execute('SELECT u.id,u.name,CASE WHEN f.user_id IS NOT NULL THEN "" ELSE u.email END AS email,u.role,u.approved,f.login_name FROM users u LEFT JOIN offline_owners f ON f.user_id=u.id WHERE u.id NOT IN (SELECT user_id FROM account_deletions) ORDER BY u.id')],management_invitations=[dict(r) for r in c.execute('SELECT email,name,expires,checked_at FROM management_access a WHERE active=1 AND NOT EXISTS (SELECT 1 FROM users u WHERE lower(u.email)=lower(a.email)) ORDER BY checked_at DESC')])

    @app.post('/api/admin/access/accounts/<int:uid>/disable')
    @auth(True)
    def disable_account(uid):
        if uid==request.user['id']:abort(400,description='Eigenes Administrationskonto nicht über diesen Weg sperren.')
        with db() as c:
            u=c.execute('SELECT * FROM users WHERE id=?',(uid,)).fetchone()
            if not u:abort(404)
            if u['role']=='admin' and c.execute("SELECT count(*) FROM users WHERE role='admin' AND approved=1").fetchone()[0]<=1:abort(400,description='Letztes Administrationskonto darf nicht gesperrt werden.')
            c.execute('UPDATE offline_invites SET used=1 WHERE owner_id=?',(u['owner_id'],));c.execute('UPDATE users SET approved=0 WHERE id=?',(uid,));c.execute('DELETE FROM access_sessions WHERE user_id=?',(uid,));c.execute('UPDATE access_otps SET used=1 WHERE user_id=?',(uid,));audit(c,'account_disabled',f'Konto {uid}')
        return jsonify(ok=True)

    @app.post('/api/admin/documents/<int:did>/release-unit')
    @auth(True)
    def release_private_document(did):
        import json
        if preview:abort(403)
        if (request.get_json(silent=True) or {}).get('history_checked') is not True:abort(400,description='Berechtigung auch für historische personenbezogene Daten ausdrücklich prüfen.')
        with db() as c:
            d=c.execute('SELECT * FROM documents WHERE id=?',(did,)).fetchone()
            if not d or d['unit_id'] is None:abort(400,description='Nur private wohnungsbezogene Dokumente hier freigeben.')
            u=c.execute("SELECT * FROM property_units WHERE id=? AND kind='unit'",(d['unit_id'],)).fetchone()
            if not u or not u['owner_id']:abort(400,description='Wohnung noch keiner Eigentümerpartei zugeordnet.')
            recipients=[r[0] for r in c.execute("SELECT x.id FROM users x WHERE x.owner_id=? AND x.approved=1 AND x.role='member' AND (EXISTS(SELECT 1 FROM owner_access a WHERE a.owner_id=x.owner_id AND lower(a.email)=lower(x.email) AND a.active=1) OR EXISTS(SELECT 1 FROM offline_owners f WHERE f.user_id=x.id AND f.active=1))",(u['owner_id'],))]
            if not recipients:abort(400,description='Noch kein aktiviertes und zugelassenes Eigentümerkonto für diese Wohnung vorhanden.')
            c.execute("UPDATE documents SET recipients=?,audience='unit' WHERE id=?",(json.dumps(recipients),did));audit(c,'private_document_explicit_release',f'Dokument {did}; Wohnung {u["unit_number"]}; Empfänger {recipients}; Altaktenberechtigung manuell bestätigt')
        return jsonify(ok=True,count=len(recipients),message='Datei ausschließlich für die geprüfte aktuelle Eigentümerpartei freigegeben.')

    def register_secure():
        if preview:return app.extensions['legacy_auth']['register']()
        if os.environ.get('LEGAL_READY')!='1':return jsonify(error='Registrierung noch nicht freigegeben: Betreiberangaben und Rechtstexte müssen vervollständigt werden.'),503
        j=request.get_json(silent=True) or {};email=address();limits(email,'register')
        password=j.get('password','')
        if not isinstance(password,str) or not 14<=len(password)<=256:abort(400,description='Passwort muss 14 bis 256 Zeichen haben.')
        if j.get('terms') is not True:abort(400,description='Nutzungsbedingungen und Datenschutzhinweise bitte lesen und bestätigen.')
        with db() as c:r=c.execute('SELECT a.*,o.label,o.address FROM owner_access a JOIN owners o ON o.id=a.owner_id WHERE lower(a.email)=? AND a.active=1',(email,)).fetchone();exists=c.execute('SELECT id FROM users WHERE lower(email)=?',(email,)).fetchone()
        hashed=generate_password_hash(password)
        portal=j.get('portal','owner')
        if portal not in ['owner','management']:abort(400,description='Für diesen Bereich ist keine öffentliche Aktivierung vorgesehen.')
        if portal=='management':
            with db() as c:a=c.execute('SELECT email FROM management_access WHERE lower(email)=? AND active=1 AND expires>?',(email,time.time())).fetchone()
            return issue('management_register',email,payload={'password':hashed,'terms':'2026-12-01'},real=bool(a and not exists))
        return issue('register',email,owner_id=r['owner_id'] if r else None,payload={'password':hashed,'terms':'2026-12-01'},real=bool(r and not exists))

    def login_secure():
        if preview:return app.extensions['legacy_auth']['login']()
        j=request.get_json(silent=True) or {}
        portal=j.get('portal')
        if portal is not None and portal not in ['owner','management','admin']:abort(400)
        if str(j.get('email','')).upper().startswith('HK-') and portal not in [None,'owner']:return jsonify(error='Bitte den Eigentümereingang für diese Zugangskennung verwenden.'),400
        offline=app.extensions['offline_login'](j)
        if offline is not None:return offline
        email=address();limits(email,'login');password=j.get('password','')
        if not isinstance(password,str) or len(password)>256:abort(400)
        with db() as c:u=c.execute('SELECT * FROM users WHERE lower(email)=?',(email,)).fetchone();eligible=bool(u and u['approved'] and allowed(c,u))
        # Auch unbekannte Konten durchlaufen eine teure Passwortprüfung.
        candidate=u['password'] if u else generate_password_hash('not-a-real-password-'+secrets.token_hex(8))
        if not check_password_hash(candidate,password) or not eligible:return jsonify(error='Anmeldung nicht möglich. Zugangsdaten oder Freigabe prüfen.'),400
        if portal is not None and {'owner':'member','management':'management','admin':'admin'}[portal]!=u['role']:return jsonify(error='Anmeldung für diesen Eingang nicht möglich. Bitte den passenden Zugang wählen.'),400
        return issue('login',email,owner_id=u['owner_id'],user_id=u['id'])

    @app.post('/api/access/verify')
    def verify():
        import json
        if preview:abort(403)
        j=request.get_json(silent=True) or {};cid=j.get('challenge','');code=j.get('code','')
        if not isinstance(cid,str) or len(cid)>100 or not isinstance(code,str) or len(code)>16:abort(400)
        throttle('verify:ip:'+str(request.remote_addr),40,900);valid=False;u=None
        with db() as c:
            c.execute('BEGIN IMMEDIATE');r=c.execute('SELECT * FROM access_otps WHERE id=?',(cid,)).fetchone()
            if r and not r['used'] and r['attempts']<5 and r['expires']>time.time() and hmac.compare_digest(r['binding'],binding()):
                c.execute('UPDATE access_otps SET attempts=attempts+1 WHERE id=?',(cid,));valid=hmac.compare_digest(r['code_hash'],digest(cid+':'+code))
                if valid:
                    if r['purpose']=='management_register':
                        a=c.execute('SELECT * FROM management_access WHERE lower(email)=? AND active=1 AND expires>?',(r['email'],time.time())).fetchone()
                        valid=bool(a and not c.execute('SELECT id FROM users WHERE lower(email)=?',(r['email'],)).fetchone())
                        if valid:
                            payload=json.loads(r['payload'])
                            cur=c.execute("INSERT INTO users(name,email,address,password,role,approved,owner_id,can_vote,created) VALUES(?,?,?,?,'management',1,NULL,0,?)",(a['name'],r['email'],'Hausverwaltung',payload['password'],now()))
                            u=c.execute('SELECT * FROM users WHERE id=?',(cur.lastrowid,)).fetchone()
                            c.execute('UPDATE management_access SET active=0 WHERE lower(email)=?',(r['email'],))
                            c.execute("UPDATE access_otps SET used=1,payload='{}' WHERE lower(email)=? AND purpose='management_register'",(r['email'],))
                            audit(c,'management_account_activated',f'Konto {u["id"]}; Passwort selbst gesetzt; Bedingungen {payload["terms"]}; E-Mail-OTP bestätigt; nur PDF-Rechnungseingang')
                    elif r['purpose']=='register':
                        a=c.execute('SELECT a.*,o.label,o.address FROM owner_access a JOIN owners o ON o.id=a.owner_id WHERE a.owner_id=? AND lower(a.email)=? AND a.active=1',(r['owner_id'],r['email'])).fetchone()
                        valid=bool(a and not c.execute('SELECT id FROM users WHERE lower(email)=?',(r['email'],)).fetchone())
                        if valid:
                            payload=json.loads(r['payload']);cur=c.execute("INSERT INTO users(name,email,address,password,role,approved,owner_id,can_vote,created) VALUES(?,?,?,?,'member',1,?,0,?)",(a['label'],r['email'],a['address'],payload['password'],a['owner_id'],now()));u=c.execute('SELECT * FROM users WHERE id=?',(cur.lastrowid,)).fetchone();audit(c,'owner_account_activated',f'Partei {a["owner_id"]}; Bedingungen {payload["terms"]}; E-Mail-OTP bestätigt')
                    else:
                        u=c.execute('SELECT * FROM users WHERE id=? AND lower(email)=?',(r['user_id'],r['email'])).fetchone();valid=bool(u and u['approved'] and allowed(c,u))
                    c.execute("UPDATE access_otps SET used=1,payload='{}' WHERE id=?",(cid,))
            # Fehlversuche müssen auch bei negativer Antwort committed werden.
        if not valid or not u:return jsonify(error='Code ungültig, abgelaufen oder Zugang nicht freigegeben.'),400
        session.clear();session['uid']=u['id'];session['credential']=hashlib.sha256(u['password'].encode()).hexdigest();session['csrf']=secrets.token_urlsafe(32);session['access_sid']=secrets.token_urlsafe(40);session.permanent=True
        with db() as c:
            t=time.time();c.execute('INSERT INTO access_sessions VALUES(?,?,?,?,?)',(digest(session['access_sid']),u['id'],t,t,t+28800));audit(c,'secure_login',f'Konto {u["id"]}; E-Mail-OTP')
        return jsonify(ok=True)

    def forgot_secure():
        if preview:return jsonify(error='Passwort-Reset nur in der geschützten Installation mit eingerichtetem E-Mail-Dienst.'),503
        email=address();limits(email,'forgot')
        public=os.environ.get('PUBLIC_URL','');parsed=urlsplit(public)
        if parsed.scheme!='https' or not parsed.hostname or parsed.query or parsed.fragment:return jsonify(error='HTTPS-Portaladresse ist noch nicht eingerichtet.'),503
        with db() as c:u=c.execute('SELECT * FROM users WHERE lower(email)=?',(email,)).fetchone();eligible=bool(u and u['approved'] and allowed(c,u))
        if eligible:
            from datetime import datetime,timezone,timedelta
            token=secrets.token_urlsafe(40);th=hashlib.sha256(token.encode()).hexdigest();expiry=(datetime.now(timezone.utc)+timedelta(minutes=30)).isoformat(timespec='seconds')
            with db() as c:c.execute('UPDATE resets SET used=1 WHERE user_id=?',(u['id'],));c.execute('INSERT INTO resets(user_id,token_hash,expires) VALUES(?,?,?)',(u['id'],th,expiry))
            try:send_security_mail(email,'Hauskreis 24 · Passwort zurücksetzen',f'Passwort innerhalb von 30 Minuten zurücksetzen:\n{public.rstrip("/")}/?reset={token}\n\nLink nicht weitergeben. Anschließend ist erneut ein E-Mail-Sicherheitscode erforderlich.')
            except Exception:
                with db() as c:c.execute('UPDATE resets SET used=1 WHERE token_hash=?',(th,))
                return jsonify(error='Sicherheits-E-Mail momentan nicht verfügbar.'),503
        return jsonify(message='Falls ein freigegebenes Konto besteht, erhalten Sie einen einmaligen Reset-Link. Gültigkeit: 30 Minuten.')

    def logout_secure():
        with db() as c:c.execute('DELETE FROM access_sessions WHERE id_hash=?',(digest(session.get('access_sid','')),))
        session.clear();return jsonify(ok=True)
    if not preview:
        app.view_functions.update(register=register_secure,login=login_secure,forgot=forgot_secure,logout=logout_secure)
    return allowed
