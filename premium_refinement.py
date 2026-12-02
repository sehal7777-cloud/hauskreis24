"""Additive migrations; protected voice messages and admin-only account/data actions."""
import io,re,secrets,hashlib
from flask import request,jsonify,abort,send_file

def install_refinement(app,db,auth,audit,now,preview,limited):
    with db() as c:
        c.executescript('''CREATE TABLE IF NOT EXISTS chat_audio(comment_id INTEGER PRIMARY KEY REFERENCES comments(id),mime TEXT NOT NULL,content BLOB NOT NULL,sha256 TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS retired_owners(owner_id INTEGER PRIMARY KEY,retired TEXT NOT NULL,retired_by INTEGER NOT NULL);
''')
    @app.post('/api/topics/<int:tid>/voice')
    @auth()
    def voice_upload(tid):
        limited('voice:'+str(request.user['id']),30,3600)
        f=request.files.get('file');nonce=request.form.get('client_nonce','')
        if not f or not re.fullmatch(r'[A-Za-z0-9_-]{12,100}',nonce):abort(400,description='Aufnahme oder Nachrichtenkennung fehlt.')
        content=f.read(8*1024*1024+1)
        if not 128<=len(content)<=8*1024*1024:abort(400,description='Aufnahme leer oder größer als 8 MB.')
        mime=f.mimetype
        valid=(mime=='audio/webm' and content.startswith(b'\x1aE\xdf\xa3')) or (mime=='audio/ogg' and content.startswith(b'OggS')) or (mime in ('audio/mp4','audio/x-m4a') and content[4:8]==b'ftyp')
        if not valid:abort(400,description='Nur WebM-, Ogg- oder M4A-Sprachaufnahmen zulässig.')
        mime='audio/mp4' if mime=='audio/x-m4a' else mime
        digest=hashlib.sha256(content).hexdigest()
        with db() as c:
            c.execute('BEGIN IMMEDIATE')
            if not c.execute('SELECT id FROM topics WHERE id=?',(tid,)).fetchone():abort(404)
            old=c.execute('SELECT c.id,c.topic_id,a.sha256 FROM comments c LEFT JOIN chat_audio a ON a.comment_id=c.id WHERE c.user_id=? AND c.client_nonce=?',(request.user['id'],nonce)).fetchone()
            if old:
                if old['topic_id']!=tid or old['sha256']!=digest:abort(409,description='Nachrichtenkennung bereits anders verwendet.')
                return jsonify(ok=True,id=old['id'],duplicate=True)
            cur=c.execute('INSERT INTO comments(topic_id,body,user_id,created,client_nonce) VALUES(?,?,?,?,?)',(tid,'Sprachnachricht',request.user['id'],now(),nonce))
            c.execute('INSERT INTO chat_audio VALUES(?,?,?,?)',(cur.lastrowid,mime,content,digest));audit(c,'voice_message_created',str(tid))
        return jsonify(ok=True,id=cur.lastrowid)

    @app.get('/api/comments/<int:cid>/audio')
    @auth()
    def voice_play(cid):
        with db() as c:r=c.execute('SELECT a.mime,a.content FROM chat_audio a JOIN comments c ON c.id=a.comment_id JOIN topics t ON t.id=c.topic_id WHERE c.id=?',(cid,)).fetchone()
        if not r:abort(404)
        response=send_file(io.BytesIO(r['content']),mimetype=r['mime'],conditional=True,download_name='Sprachnachricht')
        response.headers['Cache-Control']='private, no-store';response.headers['X-Content-Type-Options']='nosniff'
        return response

    def eligible(c):
        result=[];skipped=[]
        for u in c.execute("SELECT * FROM users WHERE role='member' AND id NOT IN (SELECT user_id FROM account_deletions)"):
            reason=None
            if not u['owner_id'] or c.execute('SELECT owner_id FROM retired_owners WHERE owner_id=?',(u['owner_id'],)).fetchone():reason='Keine aktive eindeutige Eigentümerzuordnung'
            elif c.execute('SELECT owner_id FROM offline_owners WHERE user_id=?',(u['id'],)).fetchone():reason='Persönlichen Einmalcode getrennt prüfen'
            elif c.execute("SELECT count(*) FROM users WHERE role='member' AND owner_id=? AND id NOT IN (SELECT user_id FROM account_deletions)",(u['owner_id'],)).fetchone()[0]!=1:reason='Mehrere Konten derselben Partei einzeln prüfen'
            elif not c.execute('SELECT owner_id FROM owner_access WHERE owner_id=? AND lower(email)=lower(?) AND active=1',(u['owner_id'],u['email'])).fetchone():reason='Geprüfte E-Mail-Zugangsfreigabe fehlt'
            if reason:skipped.append(dict(id=u['id'],name=u['name'],reason=reason))
            else:result.append(dict(id=u['id'],name=u['name'],approved=bool(u['approved'])))
        return result,skipped
    @app.get('/api/admin/access/accounts/bulk-enable')
    @auth(True)
    def bulk_preview():
        with db() as c:items,skipped=eligible(c)
        return jsonify(accounts=items,skipped=skipped)
    @app.post('/api/admin/access/accounts/bulk-enable')
    @auth(True)
    def bulk_enable():
        if preview:abort(403)
        j=request.get_json(silent=True) or {}
        if j.get('identity_checked') is not True or j.get('confirm') is not True:abort(400,description='Geprüfte Berechtigungen und Sammelfreigabe bestätigen.')
        with db() as c:
            c.execute('BEGIN IMMEDIATE');items,skipped=eligible(c);changed=0
            for u in items:
                if not u['approved']:c.execute('UPDATE users SET approved=1 WHERE id=?',(u['id'],));changed+=1
            audit(c,'existing_accounts_bulk_enabled',f'{changed} Konten; keine neuen Konten, keine neuen E-Mail-Freigaben, Stimmrechte unverändert')
        return jsonify(ok=True,enabled=changed,skipped=skipped)

    @app.post('/api/admin/owners/<int:oid>/edit')
    @auth(True)
    def owner_edit(oid):
        j=request.get_json(silent=True) or {};values=[]
        # Objekt-/Wohnungszuordnungen werden nicht still über Freitext geändert.
        for k,limit in [('label',300),('address',500),('notes',3000)]:
            v=j.get(k,'')
            if not isinstance(v,str) or len(v)>limit or (k=='label' and not v.strip()):abort(400)
            values.append(v.strip())
        with db() as c:
            if not c.execute('SELECT id FROM owners WHERE id=? AND id NOT IN (SELECT owner_id FROM retired_owners)',(oid,)).fetchone():abort(404)
            c.execute('UPDATE owners SET label=?,address=?,notes=? WHERE id=?',(*values,oid));audit(c,'owner_corrected',f'Partei {oid}; Stammdaten, keine Konto- oder Wohnungsänderung')
        return jsonify(ok=True)
    @app.post('/api/admin/owners/<int:oid>/delete')
    @auth(True)
    def owner_retire(oid):
        if (request.get_json(silent=True) or {}).get('confirm') is not True:abort(400)
        with db() as c:
            c.execute('BEGIN IMMEDIATE')
            if not c.execute('SELECT id FROM owners WHERE id=?',(oid,)).fetchone():abort(404)
            if c.execute("SELECT id FROM users WHERE owner_id=? AND role='admin'",(oid,)).fetchone():abort(400,description='Eigentümerpartei eines Administrationskontos zuerst gesondert prüfen.')
            if c.execute("SELECT id FROM polls WHERE kind='formal' AND status='open' AND deleted_at IS NULL").fetchone():abort(409,description='Während eines laufenden formellen Verfahrens keine Eigentümerpartei entfernen.')
            c.execute('INSERT OR IGNORE INTO retired_owners VALUES(?,?,?)',(oid,now(),request.user['id']))
            c.execute('UPDATE owners SET email=? WHERE id=?',('',oid));c.execute('UPDATE owner_access SET active=0 WHERE owner_id=?',(oid,));c.execute('UPDATE offline_owners SET active=0 WHERE owner_id=?',(oid,));c.execute('UPDATE offline_invites SET used=1 WHERE owner_id=?',(oid,))
            c.execute('DELETE FROM access_sessions WHERE user_id IN (SELECT id FROM users WHERE owner_id=?)',(oid,));c.execute('UPDATE access_otps SET used=1 WHERE user_id IN (SELECT id FROM users WHERE owner_id=?)',(oid,));c.execute('UPDATE users SET approved=0,can_vote=0 WHERE owner_id=?',(oid,))
            audit(c,'owner_retired',f'Partei {oid}; aus aktivem Verzeichnis entfernt; historische Referenzen geschützt')
        return jsonify(ok=True,message='Eigentümerpartei aus aktivem Verzeichnis entfernt, Kontaktadresse gelöscht und Zugänge gesperrt. Historische Namen und Referenzen bleiben in geschützten Unterlagen erhalten. Keine automatische Neuzuordnung oder Löschung von Belegen.')

    @app.post('/api/property/records/<int:rid>/delete')
    @auth(True)
    def record_delete(rid):
        if (request.get_json(silent=True) or {}).get('confirm') is not True:abort(400)
        with db() as c:
            c.execute('BEGIN IMMEDIATE')
            if not c.execute('SELECT id FROM property_records WHERE id=?',(rid,)).fetchone():abort(404)
            if c.execute('SELECT id FROM documents WHERE record_id=?',(rid,)).fetchone() or c.execute('SELECT record_id FROM property_allocations WHERE record_id=?',(rid,)).fetchone():abort(409,description='Verknüpfte Belege oder Kostenanteile zuerst gesondert prüfen; keine automatische Kaskadenlöschung.')
            c.execute('DELETE FROM property_records WHERE id=?',(rid,));audit(c,'property_record_deleted',str(rid))
        return jsonify(ok=True)
