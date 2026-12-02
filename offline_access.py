"""Persönlich übergebene Einmal-Einladung für geprüfte Eigentümer ohne E-Mail.
Bewusster Passwort-Sonderzugang, kein Ersatz für Admin-E-Mail-OTP.
"""
import secrets,time,hashlib,hmac,os
from flask import request,jsonify,abort,session
from werkzeug.security import generate_password_hash,check_password_hash

def install_offline_access(app,db,auth,audit,now,preview,digest,throttle):
    with db() as c:c.executescript('''
CREATE TABLE IF NOT EXISTS offline_owners(owner_id INTEGER PRIMARY KEY REFERENCES owners(id),login_name TEXT NOT NULL UNIQUE COLLATE NOCASE,user_id INTEGER UNIQUE REFERENCES users(id),active INTEGER NOT NULL DEFAULT 1,checked_by INTEGER NOT NULL,checked_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS offline_invites(id TEXT PRIMARY KEY,owner_id INTEGER NOT NULL,code_hash TEXT NOT NULL,purpose TEXT NOT NULL,expires REAL NOT NULL,attempts INTEGER NOT NULL DEFAULT 0,used INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS account_deletions(user_id INTEGER PRIMARY KEY,deleted TEXT NOT NULL,deleted_by INTEGER NOT NULL);
''')
    def offline_allowed(c,u):
        return bool(u['role']=='member' and c.execute('SELECT owner_id FROM offline_owners WHERE user_id=? AND owner_id=? AND active=1',(u['id'],u['owner_id'])).fetchone())
    app.extensions['offline_allowed']=offline_allowed
    def login_session(u,method):
        session.clear();session['uid']=u['id'];session['credential']=hashlib.sha256(u['password'].encode()).hexdigest();session['csrf']=secrets.token_urlsafe(32);session['access_sid']=secrets.token_urlsafe(40);session.permanent=True
        with db() as c:
            t=time.time();c.execute('INSERT INTO access_sessions VALUES(?,?,?,?,?)',(digest(session['access_sid']),u['id'],t,t,t+28800));audit(c,'secure_login',f'Konto {u["id"]}; {method}')
    def offline_login(j):
        login=j.get('login_name',j.get('email',''))
        if not isinstance(login,str) or not login.lower().startswith('hk-'):return None
        if len(login)>60:abort(400)
        throttle('offline-login:account:'+login.lower(),5,900);throttle('offline-login:ip:'+str(request.remote_addr),25,900)
        pw=j.get('password','')
        if not isinstance(pw,str) or len(pw)>256:abort(400)
        with db() as c:u=c.execute('SELECT u.* FROM users u JOIN offline_owners o ON o.user_id=u.id WHERE lower(o.login_name)=?',(login.lower(),)).fetchone();valid=bool(u and u['approved'] and offline_allowed(c,u))
        candidate=u['password'] if u else generate_password_hash('not-an-account-'+secrets.token_hex(8))
        if not check_password_hash(candidate,pw) or not valid:return jsonify(error='Anmeldung nicht möglich. Zugangsdaten oder Freigabe prüfen.'),400
        login_session(u,'Passwort-Sonderzugang ohne E-Mail');return jsonify(ok=True,offline_login=True)
    app.extensions['offline_login']=offline_login

    @app.post('/api/admin/access/owners/<int:oid>/offline-code')
    @auth(True)
    def issue_offline_code(oid):
        if preview:abort(403)
        j=request.get_json(silent=True) or {}
        if j.get('identity_checked') is not True:abort(400,description='Identität und Eigentümerberechtigung vor persönlicher Übergabe prüfen.')
        cid=secrets.token_urlsafe(18);code=secrets.token_urlsafe(24);expires=time.time()+72*3600
        with db() as c:
            c.execute('BEGIN IMMEDIATE');owner=c.execute('SELECT * FROM owners WHERE id=? AND id NOT IN (SELECT owner_id FROM retired_owners)',(oid,)).fetchone()
            if not owner:abort(404)
            if owner['email'] or c.execute('SELECT owner_id FROM owner_access WHERE owner_id=? AND active=1',(oid,)).fetchone():abort(400,description='E-Mail-Zugang vorhanden. Diesen prüfen bzw. wiederherstellen; nicht umgehen.')
            r=c.execute('SELECT * FROM offline_owners WHERE owner_id=?',(oid,)).fetchone()
            if c.execute('SELECT id FROM users WHERE owner_id=? AND id NOT IN (SELECT user_id FROM offline_owners WHERE user_id IS NOT NULL) AND id NOT IN (SELECT user_id FROM account_deletions)',(oid,)).fetchone():abort(400,description='Für diese Partei besteht bereits ein anderes Konto. Zuerst Zugang prüfen.')
            login=r['login_name'] if r else 'HK-'+secrets.token_hex(6).upper();uid=r['user_id'] if r else None
            if uid:
                u=c.execute('SELECT * FROM users WHERE id=?',(uid,)).fetchone()
                if not u or u['role']!='member' or c.execute('SELECT user_id FROM account_deletions WHERE user_id=?',(uid,)).fetchone():abort(400)
                c.execute('DELETE FROM access_sessions WHERE user_id=?',(uid,));c.execute('UPDATE users SET approved=0 WHERE id=?',(uid,))
            c.execute('INSERT INTO offline_owners VALUES(?,?,?,1,?,?) ON CONFLICT(owner_id) DO UPDATE SET active=1,checked_by=excluded.checked_by,checked_at=excluded.checked_at',(oid,login,uid,request.user['id'],now()))
            c.execute('UPDATE offline_invites SET used=1 WHERE owner_id=?',(oid,));c.execute('INSERT INTO offline_invites VALUES(?,?,?,?,?,0,0)',(cid,oid,digest(cid+':'+code),'reset' if uid else 'activate',expires));audit(c,'offline_invite_issued',f'Partei {oid}; Identität persönlich geprüft; Einmalcode 72 Stunden; bestehende Sitzungen widerrufen')
        return jsonify(login_name=login,invitation=cid,code=code,expires=expires,message='Nur jetzt sichtbar. Zugangsdaten persönlich oder per Brief übergeben, nicht im gemeinsamen Dokumentbereich speichern. Code gilt 72 Stunden und nur einmal. Bei Neuausgabe ist der alte Code ungültig.')

    @app.post('/api/access/offline/activate')
    def activate_offline():
        if preview:abort(403)
        if os.environ.get('LEGAL_READY')!='1':return jsonify(error='Betreiberangaben und Rechtstexte noch nicht freigegeben.'),503
        j=request.get_json(silent=True) or {};login=j.get('login_name','');cid=j.get('invitation','');code=j.get('code','');pw=j.get('password','')
        if not all(isinstance(x,str) for x in [login,cid,code,pw]) or len(login)>60 or len(cid)>60 or len(code)>100:abort(400)
        if not 14<=len(pw)<=256 or j.get('terms') is not True:abort(400,description='Passwort mit 14–256 Zeichen und Zustimmung zu den Nutzungsbedingungen erforderlich.')
        throttle('offline-activate:ip:'+str(request.remote_addr),20,900);hashed=generate_password_hash(pw);valid=False
        with db() as c:
            c.execute('BEGIN IMMEDIATE');r=c.execute('SELECT i.*,o.login_name,o.user_id,o.active FROM offline_invites i JOIN offline_owners o ON o.owner_id=i.owner_id WHERE i.id=? AND lower(o.login_name)=?',(cid,login.lower())).fetchone()
            if r and r['active'] and not r['used'] and r['attempts']<5 and r['expires']>time.time():
                c.execute('UPDATE offline_invites SET attempts=attempts+1 WHERE id=?',(cid,));valid=hmac.compare_digest(r['code_hash'],digest(cid+':'+code))
                if valid:
                    owner=c.execute('SELECT * FROM owners WHERE id=?',(r['owner_id'],)).fetchone();valid=bool(owner and not owner['email'] and not c.execute('SELECT owner_id FROM owner_access WHERE owner_id=? AND active=1',(r['owner_id'],)).fetchone())
                if valid:
                    if r['user_id']:
                        u=c.execute("SELECT * FROM users WHERE id=? AND role='member' AND owner_id=?",(r['user_id'],r['owner_id'])).fetchone();valid=bool(u and not c.execute('SELECT user_id FROM account_deletions WHERE user_id=?',(r['user_id'],)).fetchone())
                        if valid:c.execute('UPDATE users SET password=?,approved=1 WHERE id=?',(hashed,u['id']));uid=u['id']
                    else:
                        cur=c.execute("INSERT INTO users(name,email,address,password,role,approved,owner_id,can_vote,created) VALUES(?,?,?,?,'member',1,?,0,?)",(owner['label'],r['login_name'],owner['address'],hashed,owner['id'],now()));uid=cur.lastrowid;c.execute('UPDATE offline_owners SET user_id=? WHERE owner_id=?',(uid,owner['id']))
                if valid:
                    c.execute('UPDATE offline_invites SET used=1 WHERE owner_id=?',(r['owner_id'],));c.execute('DELETE FROM access_sessions WHERE user_id=?',(uid,));audit(c,'offline_account_activated',f'Partei {r["owner_id"]}; Bedingungen 2026-12-01; Passwort-Sonderzugang ohne E-Mail, keine automatische Stimme')
        if not valid:return jsonify(error='Freigabe ungültig, abgelaufen oder bereits verwendet. Administration kontaktieren.'),400
        # Keine automatische Anmeldung; neuer Passwortlogin erforderlich.
        return jsonify(ok=True,message='Eigenes Passwort gespeichert. Jetzt mit Zugangskennung und Passwort anmelden. Einmalcode nicht erneut nutzbar.')

    @app.post('/api/admin/access/accounts/<int:uid>/enable')
    @auth(True)
    def enable_account(uid):
        if preview:abort(403)
        if (request.get_json(silent=True) or {}).get('identity_checked') is not True:abort(400)
        with db() as c:
            u=c.execute('SELECT * FROM users WHERE id=?',(uid,)).fetchone()
            if not u:abort(404)
            if c.execute('SELECT owner_id FROM retired_owners WHERE owner_id=?',(u['owner_id'],)).fetchone():abort(403)
            if u['role']!='member' or c.execute('SELECT user_id FROM account_deletions WHERE user_id=?',(uid,)).fetchone():abort(403)
            if c.execute('SELECT owner_id FROM offline_owners WHERE user_id=?',(uid,)).fetchone():abort(400,description='Ohne E-Mail bitte nach Prüfung einen neuen Einmalcode ausgeben.')
            if not c.execute('SELECT owner_id FROM owner_access WHERE owner_id=? AND lower(email)=lower(?) AND active=1',(u['owner_id'],u['email'])).fetchone():abort(400,description='Zuerst geprüfte E-Mail-Adresse wieder zulassen.')
            c.execute('UPDATE users SET approved=1 WHERE id=?',(uid,));audit(c,'account_enabled',f'Konto {uid}; Identität erneut geprüft')
        return jsonify(ok=True)

    @app.post('/api/admin/access/accounts/<int:uid>/delete')
    @auth(True)
    def delete_account(uid):
        if preview:abort(403)
        if uid==request.user['id']:abort(400,description='Eigenes Administrationskonto nicht löschen.')
        if (request.get_json(silent=True) or {}).get('confirm') is not True:abort(400)
        with db() as c:
            c.execute('BEGIN IMMEDIATE');u=c.execute('SELECT * FROM users WHERE id=?',(uid,)).fetchone()
            if not u:abort(404)
            if u['role']=='admin' and c.execute("SELECT count(*) FROM users WHERE role='admin' AND approved=1").fetchone()[0]<=1:abort(400)
            c.execute('DELETE FROM access_sessions WHERE user_id=?',(uid,));c.execute('UPDATE access_otps SET used=1 WHERE user_id=?',(uid,));c.execute('UPDATE resets SET used=1 WHERE user_id=?',(uid,))
            c.execute('UPDATE offline_invites SET used=1 WHERE owner_id=?',(u['owner_id'],));c.execute('UPDATE offline_owners SET active=0,user_id=NULL WHERE user_id=?',(uid,));c.execute('UPDATE owner_access SET active=0 WHERE owner_id=?',(u['owner_id'],))
            c.execute("UPDATE users SET approved=0,can_vote=0,name='Entferntes Konto',email=?,address='',password=? WHERE id=?",('removed-'+secrets.token_hex(20),generate_password_hash(secrets.token_urlsafe(40)),uid));c.execute('INSERT OR REPLACE INTO account_deletions VALUES(?,?,?)',(uid,now(),request.user['id']));audit(c,'account_removed',f'Konto {uid}; Zugang entfernt, Referenz für Dokumente/Verfahren bleibt erhalten')
        return jsonify(ok=True,message='Zugang entfernt und Sitzungen beendet. Referenzen in vorhandenen Dateien, Prüfprotokollen und Verfahren bleiben erhalten; keine automatische Löschung rechtlich relevanter Unterlagen.')
