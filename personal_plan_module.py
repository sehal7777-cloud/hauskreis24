"""Owner-specific yearly PDF plans, reviewed replacement, protected revision archive."""
import io,json,time,secrets,hashlib,hmac,base64
from pathlib import Path
from flask import request,jsonify,abort
from werkzeug.utils import secure_filename
from cryptography.fernet import Fernet,InvalidToken
from pypdf import PdfReader

def install_personal_plans(app,db,auth,audit,now,preview,limited,upload_dir,document_access):
    key=app.secret_key.encode() if isinstance(app.secret_key,str) else app.secret_key
    cipher=Fernet(base64.urlsafe_b64encode(hmac.new(key,b'hauskreis-personal-plans-v1',hashlib.sha256).digest()))
    with db() as c:c.executescript('''
CREATE TABLE IF NOT EXISTS personal_plan_revisions(stored TEXT PRIMARY KEY,unit_id INTEGER NOT NULL,year INTEGER NOT NULL,replacement_stored TEXT NOT NULL,replaced TEXT NOT NULL,replaced_by INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS personal_plan_previews(token TEXT PRIMARY KEY,user_id INTEGER NOT NULL,payload TEXT NOT NULL,expires REAL NOT NULL,used INTEGER NOT NULL DEFAULT 0);
CREATE TRIGGER IF NOT EXISTS personal_plan_account_deleted AFTER INSERT ON account_deletions BEGIN DELETE FROM personal_plan_previews WHERE user_id=NEW.user_id; END;
CREATE TRIGGER IF NOT EXISTS personal_plan_owner_retired AFTER INSERT ON retired_owners BEGIN DELETE FROM personal_plan_previews WHERE user_id IN (SELECT id FROM users WHERE owner_id=NEW.owner_id); END;
''')
    def live():
        if preview:abort(403,description='Eigene Wirtschaftspläne nur in der geschützten Installation hochladen, nicht in der öffentlichen Vorschau.')
    def unit_access(c,uid):
        u=c.execute('SELECT * FROM property_units WHERE id=?',(uid,)).fetchone()
        if not u or u['kind']!='unit':abort(400,description='Bitte eine eigene Wohnung auswählen, keine Haus-/Gemeinschaftsakte.')
        if request.user['role']!='admin' and (request.user['role']!='member' or not request.user['owner_id'] or u['owner_id']!=request.user['owner_id']):abort(403)
        if u['owner_id'] and c.execute('SELECT owner_id FROM retired_owners WHERE owner_id=?',(u['owner_id'],)).fetchone():abort(403)
        return u
    def active(c,uid,year):return [dict(r) for r in c.execute("SELECT d.* FROM documents d WHERE unit_id=? AND document_year=? AND category='personal_plan' AND NOT EXISTS(SELECT 1 FROM personal_plan_revisions r WHERE r.stored=d.stored) ORDER BY id",(uid,year))]
    def state_filter(c,documents):
        old={r['stored'] for r in c.execute('SELECT stored FROM personal_plan_revisions')}
        return [d for d in documents if d['stored'] not in old]
    app.extensions['personal_plan_filter']=state_filter
    def ensure_active(c,d):
        if d and d['category']=='personal_plan' and c.execute('SELECT stored FROM personal_plan_revisions WHERE stored=?',(d['stored'],)).fetchone():abort(409,description='Dieser Wirtschaftsplan wurde ersetzt. Für einen Zahlenabgleich bitte die aktuelle Fassung verwenden.')
    app.extensions['personal_plan_require_active']=ensure_active
    def retire_source(c,d):
        if d['category']!='personal_plan':return
        c.execute("UPDATE property_comparison_values SET coverage_confirmed=0 WHERE scope='unit' AND entity_id=? AND year=? AND kind='plan' AND metric IN (SELECT metric FROM pdf_import_sources WHERE scope='unit' AND entity_id=? AND year=? AND kind='plan' AND document_id=?)",(d['unit_id'],d['document_year'],d['unit_id'],d['document_year'],d['id']))
    app.extensions['personal_plan_retire_source']=retire_source

    def guard_upload(c,uid,year,category,f):
        if category!='personal_plan':return
        live();unit_access(c,uid)
        if Path(f.filename).suffix.lower()!='.pdf':abort(400,description='Persönlichen Wirtschaftsplan bitte als PDF hochladen.')
        if active(c,uid,year):abort(409,description='Für diese Wohnung und dieses Jahr ist schon ein Wirtschaftsplan hinterlegt. Im Bereich Wirtschaftsplan die Vorschau und bestätigte Ersetzung verwenden.')
        try:
            reader=PdfReader(io.BytesIO(f.read()),strict=False)
            if reader.is_encrypted or not 1<=len(reader.pages)<=500:raise ValueError()
        except Exception:abort(400,description='Bitte eine lesbare, unverschlüsselte PDF mit 1–500 Seiten verwenden.')
        finally:f.stream.seek(0)
    app.extensions['personal_plan_upload_guard']=guard_upload
    def guard_edit(c,d,year):
        if d['category']!='personal_plan':return
        ensure_active(c,d)
        if any(x['id']!=d['id'] for x in active(c,d['unit_id'],year)):abort(409,description='Im Zieljahr existiert bereits ein Wirtschaftsplan. Keine stillschweigende Ersetzung durch Jahreskorrektur.')
    app.extensions['personal_plan_edit_guard']=guard_edit
    def snapshot(docs):return [{k:d[k] for k in ['id','stored','name','document_year','unit_id','size','audience','recipients','user_id']} for d in docs]
    @app.post('/api/personal-plans/preview')
    @auth()
    def plan_preview():
        live();limited('personal-plan:'+str(request.user['id']),20,3600)
        try:uid=int(request.form.get('unit_id',''));year=int(request.form.get('year',''))
        except (ValueError,TypeError):abort(400,description='Wohnung und Planjahr angeben.')
        if not 1900<=year<=2200:abort(400)
        with db() as c:
            unit=unit_access(c,uid);docs=active(c,uid,year)
            if any(not document_access(d,request.user) for d in docs):abort(409,description='Vorhandene persönliche Unterlagen sind für dieses Konto nicht freigegeben. Administration um Prüfung bitten.')
        f=request.files.get('file');name=secure_filename(f.filename or '') if f else ''
        if not name or Path(name).suffix.lower()!='.pdf' or len(name)>200:abort(400,description='Bitte eigenen Wirtschaftsplan als PDF auswählen (Dateiname höchstens 200 Zeichen).')
        content=f.read(15*1024*1024+1)
        if not content.startswith(b'%PDF-') or not 1<=len(content)<=15*1024*1024:abort(400,description='Lesbare PDF bis 15 MB erforderlich.')
        try:
            pdf=PdfReader(io.BytesIO(content),strict=False)
            if pdf.is_encrypted or not 1<=len(pdf.pages)<=500:raise ValueError()
        except Exception:abort(400,description='Keine lesbare, unverschlüsselte PDF mit 1–500 Seiten.')
        sha=hashlib.sha256(content).hexdigest();token=secrets.token_urlsafe(32)
        with db() as c:
            c.execute('BEGIN IMMEDIATE');current=unit_access(c,uid);current_docs=active(c,uid,year)
            if current['owner_id']!=unit['owner_id'] or snapshot(current_docs)!=snapshot(docs):abort(409,description='Wohnung oder Planbestand geändert. Neu prüfen.')
            duplicate=c.execute('SELECT document_id FROM document_fingerprints WHERE sha256=?',(sha,)).fetchone()
            if duplicate:
                if len(docs)==1 and duplicate['document_id']==docs[0]['id']:return jsonify(duplicate=True,id=docs[0]['id'],year=year,message='Dieser identische Plan ist für diese Wohnung und dieses Jahr bereits aktuell. Nichts ersetzt.')
                abort(409,description='Diese identische Datei ist bereits hinterlegt oder archiviert. Keine zweite Kopie angelegt; Wohnung und Jahr prüfen.')
            payload=dict(unit_id=uid,owner_id=unit['owner_id'],year=year,name=name,sha=sha,content=base64.b64encode(content).decode(),expected=snapshot(docs))
            c.execute('DELETE FROM personal_plan_previews WHERE expires<? OR (user_id=? AND used=0)',(time.time(),request.user['id']))
            c.execute('INSERT INTO personal_plan_previews VALUES(?,?,?,?,0)',(token,request.user['id'],cipher.encrypt(json.dumps(payload).encode()).decode(),time.time()+1800))
        return jsonify(token=token,unit_id=uid,unit=unit['code'],year=year,name=name,size=len(content),replaces=[{k:d[k] for k in ['id','name','document_year']} for d in docs],duplicate=False)
    @app.post('/api/personal-plans/commit')
    @auth()
    def plan_commit():
        live();j=request.get_json(silent=True) or {}
        if j.get('confirm') is not True:abort(400,description='Eigene Datei, Wohnung und Planjahr bestätigen.')
        path=None
        try:
            with db() as c:
                c.execute('BEGIN IMMEDIATE');draft=c.execute('SELECT * FROM personal_plan_previews WHERE token=? AND user_id=?',(str(j.get('token','')),request.user['id'])).fetchone()
                if not draft or draft['used'] or draft['expires']<time.time():abort(409,description='Vorschau abgelaufen oder bereits verwendet. Bitte erneut prüfen.')
                try:p=json.loads(cipher.decrypt(draft['payload'].encode()))
                except (InvalidToken,ValueError):abort(409,description='Vorschau nicht mehr lesbar; neu hochladen.')
                user=c.execute('SELECT * FROM users WHERE id=?',(request.user['id'],)).fetchone()
                if not user or not user['approved'] or user['password']!=request.user['password'] or (app.extensions.get('access_check') and not app.extensions['access_check'](c,user)):abort(403)
                if user['owner_id']!=request.user['owner_id'] or user['role']!=request.user['role']:abort(409,description='Kontozuordnung geändert. Datei bitte neu prüfen.')
                unit=unit_access(c,p['unit_id']);docs=active(c,p['unit_id'],p['year'])
                if unit['owner_id']!=p['owner_id'] or snapshot(docs)!=p['expected'] or any(not document_access(d,request.user) for d in docs):abort(409,description='Zuordnung oder Planbestand seit Vorschau geändert. Nichts ersetzt; bitte neu prüfen.')
                if docs and j.get('replace_confirm') is not True:abort(400,description='Vorhandenen Plan desselben Jahres ausdrücklich ersetzen bestätigen.')
                if c.execute('SELECT sha256 FROM document_fingerprints WHERE sha256=?',(p['sha'],)).fetchone():abort(409,description='Datei zwischenzeitlich bereits gespeichert. Bitte neu prüfen.')
                recipients=[r['id'] for r in c.execute('SELECT id FROM users WHERE approved=1 AND owner_id=?',(unit['owner_id'],))] if unit['owner_id'] else []
                stored=secrets.token_hex(24)+'.pdf';path=upload_dir/stored;content=base64.b64decode(p['content'])
                with path.open('xb') as out:out.write(content)
                path.chmod(0o600)
                cur=c.execute("INSERT INTO documents(name,stored,size,audience,recipients,created,user_id,unit_id,record_id,document_year,category) VALUES(?,?,?,'unit',?,?,?,?,NULL,?,'personal_plan')",(p['name'],stored,len(content),json.dumps(recipients),now(),user['id'],unit['id'],p['year']))
                did=cur.lastrowid;c.execute('INSERT INTO document_fingerprints VALUES(?,?)',(p['sha'],did))
                for d in docs:
                    c.execute('INSERT INTO personal_plan_revisions VALUES(?,?,?,?,?,?)',(d['stored'],unit['id'],p['year'],stored,now(),user['id']))
                    retire_source(c,d)
                if docs:c.execute('UPDATE pdf_import_drafts SET used=1 WHERE document_id IN ('+','.join('?' for _ in docs)+')',tuple(d['id'] for d in docs))
                c.execute("UPDATE personal_plan_previews SET used=1,payload='' WHERE token=?",(draft['token'],));c.execute('INSERT OR IGNORE INTO property_years VALUES(?,?)',(p['year'],now()))
                audit(c,'personal_plan_saved',f'Wohnung {unit["id"]}, Planjahr {p["year"]}, Dokument {did}; {len(docs)} Fassungen ersetzt/geschützt archiviert; keine Zahlenübernahme')
        except BaseException:
            if path:
                try:path.unlink(missing_ok=True)
                except OSError:pass
            raise
        return jsonify(ok=True,id=did,year=p['year'],replaced=len(docs),message='Wirtschaftsplan gespeichert. Andere Planjahre unverändert; Zahlen nicht automatisch übernommen.')
    @app.get('/api/personal-plans/<int:uid>/history')
    @auth()
    def plan_history(uid):
        with db() as c:
            unit_access(c,uid);docs=[dict(r) for r in c.execute("SELECT d.*,r.replaced FROM documents d JOIN personal_plan_revisions r ON r.stored=d.stored WHERE d.unit_id=? ORDER BY d.document_year DESC,r.replaced DESC",(uid,))];docs=[{k:d[k] for k in ['id','name','document_year','replaced']} for d in docs if document_access(d,request.user)]
        return jsonify(documents=docs)
