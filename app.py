import re, os, sqlite3, secrets, hashlib, json, io, smtplib, time
from datetime import datetime, timezone, timedelta
from functools import wraps
from contextlib import contextmanager
from pathlib import Path
from email.message import EmailMessage
from flask import Flask, request, jsonify, session, send_file, render_template, abort
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from xml.sax.saxutils import escape
from mail_transport import mail_ready

ROOT=Path(__file__).parent
DATA=Path(os.environ.get('DATA_DIR', str(ROOT/'data'))); DATA.mkdir(parents=True,exist_ok=True)
UPLOAD=DATA/'uploads'; UPLOAD.mkdir(exist_ok=True)
PREVIEW=os.environ.get('APP_PREVIEW','0')=='1'
if PREVIEW and (DATA/'private_documents.json').exists():raise RuntimeError('Privater Datenbestand darf niemals im öffentlichen Vorschaumodus gestartet werden.')
secret=os.environ.get('SECRET_KEY')
if not secret:
    if not PREVIEW: raise RuntimeError('SECRET_KEY muss für den Echtbetrieb gesetzt sein.')
    p=DATA/'preview-secret'; p.write_text(secrets.token_hex(32)) if not p.exists() else None; secret=p.read_text()
if not PREVIEW and len(secret)<32:raise RuntimeError('SECRET_KEY muss im Echtbetrieb mindestens 32 Zeichen lang sein; empfohlen 96 zufällige Hex-Zeichen.')
app=Flask(__name__)
if os.environ.get('TRUST_PROXY')=='1':
    from werkzeug.middleware.proxy_fix import ProxyFix
    app.wsgi_app=ProxyFix(app.wsgi_app,x_for=1,x_proto=1)
if not PREVIEW and os.environ.get('PUBLIC_URL'):
    from urllib.parse import urlsplit
    app.config['TRUSTED_HOSTS']=[urlsplit(os.environ['PUBLIC_URL']).hostname]
app.config.update(SECRET_KEY=secret,MAX_CONTENT_LENGTH=15*1024*1024,SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SAMESITE='Lax',SESSION_COOKIE_SECURE=not PREVIEW,PERMANENT_SESSION_LIFETIME=timedelta(hours=8))
if PREVIEW:
    from preview_session import PreviewSessionInterface
    app.session_interface=PreviewSessionInterface()

@contextmanager
def db():
    c=sqlite3.connect(DATA/'hauskreis.sqlite',timeout=15); c.row_factory=sqlite3.Row; c.execute('PRAGMA foreign_keys=ON')
    try:
        with c: yield c
    finally: c.close()

def now(): return datetime.now(timezone.utc).isoformat(timespec='seconds')
def rows(c,q,args=()): return [dict(x) for x in c.execute(q,args).fetchall()]
def audit(c,action,detail=''):
    c.execute('INSERT INTO audit(user_id,action,detail,created) VALUES(?,?,?,?)',(session.get('uid'),action,detail,now()))

def init():
    with db() as c:
        c.executescript('''
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY,value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS owners(id INTEGER PRIMARY KEY,label TEXT NOT NULL,address TEXT NOT NULL,house TEXT NOT NULL,units TEXT NOT NULL,verified INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,name TEXT NOT NULL,email TEXT NOT NULL UNIQUE,address TEXT NOT NULL,password TEXT NOT NULL,role TEXT NOT NULL DEFAULT 'member',approved INTEGER NOT NULL DEFAULT 0,owner_id INTEGER REFERENCES owners(id),can_vote INTEGER NOT NULL DEFAULT 0,created TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS polls(id INTEGER PRIMARY KEY,title TEXT NOT NULL,body TEXT NOT NULL,kind TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'open',deadline TEXT NOT NULL,created TEXT NOT NULL,created_by INTEGER REFERENCES users(id),electorate TEXT NOT NULL,register_note TEXT NOT NULL DEFAULT '',closed TEXT);
CREATE TABLE IF NOT EXISTS votes(id INTEGER PRIMARY KEY,poll_id INTEGER NOT NULL REFERENCES polls(id),owner_id INTEGER NOT NULL REFERENCES owners(id),user_id INTEGER NOT NULL REFERENCES users(id),choice TEXT NOT NULL,declaration TEXT NOT NULL,created TEXT NOT NULL,UNIQUE(poll_id,owner_id));
CREATE TABLE IF NOT EXISTS topics(id INTEGER PRIMARY KEY,title TEXT NOT NULL,body TEXT NOT NULL,user_id INTEGER NOT NULL REFERENCES users(id),created TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS comments(id INTEGER PRIMARY KEY,topic_id INTEGER NOT NULL REFERENCES topics(id),body TEXT NOT NULL,user_id INTEGER NOT NULL REFERENCES users(id),created TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS documents(id INTEGER PRIMARY KEY,name TEXT NOT NULL,stored TEXT NOT NULL,size INTEGER NOT NULL,audience TEXT NOT NULL,recipients TEXT NOT NULL,created TEXT NOT NULL,user_id INTEGER NOT NULL REFERENCES users(id));
CREATE TABLE IF NOT EXISTS resets(id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id),token_hash TEXT UNIQUE NOT NULL,expires TEXT NOT NULL,used INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY,user_id INTEGER,action TEXT NOT NULL,detail TEXT NOT NULL,created TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS limits(key TEXT PRIMARY KEY,count INTEGER NOT NULL,until_ts REAL NOT NULL);
''')
        if 'voting_mode' not in {r[1] for r in c.execute('PRAGMA table_info(polls)')}:c.execute("ALTER TABLE polls ADD COLUMN voting_mode TEXT NOT NULL DEFAULT 'verified'")
        poll_columns={r[1] for r in c.execute('PRAGMA table_info(polls)')}
        for name,definition in [('deleted_at','TEXT'),('deleted_by','INTEGER'),('delete_reason',"TEXT NOT NULL DEFAULT ''")]:
            if name not in poll_columns:c.execute(f'ALTER TABLE polls ADD COLUMN {name} {definition}')
        if 'client_nonce' not in {r[1] for r in c.execute('PRAGMA table_info(comments)')}:c.execute('ALTER TABLE comments ADD COLUMN client_nonce TEXT')
        c.execute('CREATE UNIQUE INDEX IF NOT EXISTS comments_client_nonce ON comments(user_id,client_nonce) WHERE client_nonce IS NOT NULL')
        for k,v in {'name':'WEG · Dresdener Straße / Friedrichstraße','address':'Dresdener Straße / Friedrichstraße','units':'72','expected_owners':'67'}.items(): c.execute('INSERT OR IGNORE INTO settings VALUES(?,?)',(k,v))
        if PREVIEW and not c.execute('SELECT id FROM users LIMIT 1').fetchone(): seed(c)

def seed(c):
    names=['Anna Weber','Markus Schneider','Fatma Yilmaz','Thomas Becker','Elena Fischer','Lukas Hoffmann','Sabine Wagner','David Neumann']
    for i,name in enumerate(names,1):
        house='Dresdener Straße' if i<5 else 'Friedrichstraße'
        c.execute('INSERT INTO owners VALUES(?,?,?,?,?,1)',(i,name,f'Musterstraße {12 if i<5 else 14}, 28832 Achim',house,f'{i:02d}'+(', 12' if i==2 else '')))
        c.execute('INSERT INTO users(name,email,address,password,role,approved,owner_id,can_vote,created) VALUES(?,?,?,?,?,1,?,1,?)',(name,f'demo{i}@example.invalid',f'Musterstraße {12 if i<5 else 14}, 28832 Achim',generate_password_hash(secrets.token_urlsafe(24)),'admin' if i==1 else 'member',i,now()))
    future=(datetime.now(timezone.utc)+timedelta(days=14)).isoformat(timespec='seconds')
    polls=[('Gemeinsam die Verwaltung neu gestalten','Soll der Verwaltungsbeirat Vergleichsangebote von mindestens drei Hausverwaltungen einholen und diese allen Eigentümern zur gemeinsamen Beratung vorstellen? Dies ist ein unverbindliches Meinungsbild, keine Abberufung und keine Bestellung.','opinion'),('Fahrradstellplätze im Innenhof','Sollen wir zunächst Angebote für überdachte Fahrradstellplätze einholen? Dieses Meinungsbild löst keinen Auftrag und keine Kostenfreigabe aus.','opinion')]
    electorate=json.dumps([dict(r) for r in c.execute('SELECT * FROM owners')],ensure_ascii=False)
    for title,body,kind in polls: c.execute('INSERT INTO polls(title,body,kind,deadline,created,created_by,electorate) VALUES(?,?,?,?,?,1,?)',(title,body,kind,future,now(),electorate))
    for oid,ch in [(2,'yes'),(3,'yes'),(4,'no'),(5,'yes'),(6,'yes')]: c.execute('INSERT INTO votes(poll_id,owner_id,user_id,choice,declaration,created) VALUES(1,?,?,?,?,?)',(oid,oid,ch,'Fiktive Beispielstimme – kein echter Beschluss.',now()))
    for title,body,uid in [('Was wünschen wir uns von einer neuen Verwaltung?','Mir sind transparente Abrechnungen und eine feste Ansprechperson besonders wichtig. Was ist euch wichtig?',2),('Gemeinsamer Termin zum Kennenlernen','Lasst uns die beiden Häuser zusammenbringen. Welche Wochentage passen euch für einen ersten Austausch?',3),('Unterlagen für den Verwaltungswechsel','Hier können wir sammeln, welche Unterlagen und Vertragsfristen wir vor einer Entscheidung prüfen sollten.',1)]: c.execute('INSERT INTO topics(title,body,user_id,created) VALUES(?,?,?,?)',(title,body,uid,now()))
    c.execute('INSERT INTO comments(topic_id,body,user_id,created) VALUES(1,?,?,?)',('Eine verlässliche Rückmeldung auf Anfragen wäre mir ebenfalls wichtig.',5,now()))
    c.execute('INSERT INTO comments(topic_id,body,user_id,created) VALUES(1,?,?,?)',('Ich würde gern Angebote mit klar aufgeschlüsselten Leistungen vergleichen.',3,now()))
    (UPLOAD/'willkommen.txt').write_text('HAUSKREIS – BEISPIELDOKUMENT\n\nDiese Vorschau enthält ausschließlich fiktive Eigentümer und Stimmen.\nKeine echten personenbezogenen Daten hochladen.\n\nVor dem Echtbetrieb: Eigentümerverzeichnis, Stimmrechte, Hosting, SMTP und Datenschutz einrichten.\n',encoding='utf-8')
    c.execute('INSERT INTO documents(name,stored,size,audience,recipients,created,user_id) VALUES(?,?,?,?,?,?,1)',('Willkommen in eurer Gemeinschaft.txt','willkommen.txt',(UPLOAD/'willkommen.txt').stat().st_size,'all','[]',now()))

@app.before_request
def security():
    if not PREVIEW and not request.is_secure and request.path!='/healthz':return jsonify(error='Zugriff nur über HTTPS erlaubt.'),400
    if request.path.startswith('/api/') and request.method not in ['GET','HEAD','OPTIONS']:
        if not secrets.compare_digest(request.headers.get('X-CSRF-Token',''), session.get('csrf','unavailable')): return jsonify(error='Sicherheitsprüfung fehlgeschlagen. Bitte Seite neu laden.'),403

@app.after_request
def headers(r):
    r.headers['X-Content-Type-Options']='nosniff'
    if not PREVIEW: r.headers['X-Frame-Options']='DENY'
    r.headers['Referrer-Policy']='no-referrer' if request.path.startswith('/api/mailbox/oauth/') else 'same-origin'
    if PREVIEW and request.headers.get('Origin')=='null':
        # Public preview may be embedded in an opaque, cookie-blocking sandbox.
        r.headers['Access-Control-Allow-Origin']='null'
        r.headers['Access-Control-Allow-Methods']='GET, POST, OPTIONS'
        r.headers['Access-Control-Allow-Headers']='Content-Type, X-CSRF-Token, X-Hauskreis-Preview-Session'
        r.headers['Access-Control-Expose-Headers']='X-Hauskreis-Preview-Session, Content-Disposition'
        r.headers.add('Vary','Origin')
    r.headers['Content-Security-Policy']="default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self' blob:; media-src 'self' blob:; worker-src 'self' blob:; object-src 'none'; base-uri 'self'; form-action 'self'"
    if request.path.startswith('/api/') or request.path=='/': r.headers['Cache-Control']='no-store'
    r.headers['Permissions-Policy']='camera=(), microphone=(self), geolocation=()'
    if not PREVIEW:r.headers['Content-Security-Policy']+="; frame-ancestors 'none'"
    if not PREVIEW: r.headers['Strict-Transport-Security']='max-age=31536000'
    return r

@app.errorhandler(413)
def too_large(e): return jsonify(error='Maximal 15 MB pro Anfrage.'),413
@app.errorhandler(400)
def bad(e): return jsonify(error=str(e.description)),400
@app.errorhandler(403)
def forbidden(e): return jsonify(error='Keine Berechtigung.'),403
@app.errorhandler(404)
def missing(e): return jsonify(error='Nicht gefunden.'),404
@app.errorhandler(409)
def conflict(e):return jsonify(error=str(e.description)),409

def auth(admin=False):
    def deco(fn):
        @wraps(fn)
        def wrapped(*a,**kw):
            with db() as c: u=c.execute('SELECT * FROM users WHERE id=?',(session.get('uid'),)).fetchone()
            if not u or session.get('credential')!=hashlib.sha256(u['password'].encode()).hexdigest(): return jsonify(error='Bitte erneut anmelden.'),401
            if app.extensions.get('access_check'):
                with db() as c:
                    if not app.extensions['access_check'](c,u):return jsonify(error='Sitzung abgelaufen oder Zugang widerrufen. Bitte erneut anmelden.'),401
            if not u['approved']: return jsonify(error='Dein Konto wartet auf Freigabe durch den Administrator.'),403
            if u['role']=='management' and not ((request.method=='GET' and (request.path in ['/api/state','/api/notices'] or re.fullmatch(r'/api/documents/[0-9]+/(view|download)',request.path))) or (request.method=='POST' and request.path=='/api/documents')):abort(403,description='Hausverwaltung: ausschließlich PDF-Rechnungseingang und eigener Belegstatus. Keine weiteren Bearbeitungsrechte.')
            if admin and u['role'] not in (['admin','member'] if admin=='content' else ['admin','management'] if admin=='manage' else ['admin']): abort(403)
            request.user=dict(u); return fn(*a,**kw)
        return wrapped
    return deco

def fields(*keys):
    j=request.get_json(silent=True) or {}
    for key in keys:
        if not isinstance(j.get(key),str) or not j[key].strip(): abort(400,description=f'Bitte Feld „{key}“ ausfüllen.')
    return j

def limited(key,max_count=8,seconds=900):
    key=hashlib.sha256((key+request.remote_addr).encode()).hexdigest()
    with db() as c:
        r=c.execute('SELECT * FROM limits WHERE key=?',(key,)).fetchone(); t=time.time()
        count=r['count']+1 if r and r['until_ts']>t else 1; until=r['until_ts'] if r and r['until_ts']>t else t+seconds
        c.execute('INSERT OR REPLACE INTO limits VALUES(?,?,?)',(key,count,until))
    if count>max_count: abort(400,description='Zu viele Versuche. Bitte später erneut versuchen.')

@app.get('/')
def home(): return render_template('index.html')
@app.get('/api/session')
def get_session():
    session.setdefault('csrf',secrets.token_urlsafe(32))
    with db() as c:
        u=c.execute('SELECT id,name,email,address,role,approved,owner_id,can_vote,password FROM users WHERE id=?',(session.get('uid'),)).fetchone()
        settings={r['key']:r['value'] for r in c.execute('SELECT * FROM settings')}
    user=dict(u) if u else None
    if user:
        password=user.pop('password')
        if session.get('credential')!=hashlib.sha256(password.encode()).hexdigest(): user=None
        elif app.extensions.get('access_check'):
            with db() as c:
                if not app.extensions['access_check'](c,user):user=None
    return jsonify(csrf=session['csrf'],user=user,preview=PREVIEW,settings=settings if user or PREVIEW else {'name':'Hauskreis 24 · Eigentümerportal'},secure_auth=not PREVIEW,smtp=mail_ready())

@app.post('/api/demo')
def demo_login():
    if not PREVIEW: abort(404)
    session.clear(); session['uid']=2 if (request.json or {}).get('role')=='member' else 1; session['csrf']=secrets.token_urlsafe(32); session.permanent=True
    with db() as c: pw=c.execute('SELECT password FROM users WHERE id=?',(session['uid'],)).fetchone()[0]
    session['credential']=hashlib.sha256(pw.encode()).hexdigest()
    return jsonify(ok=True)

@app.post('/api/login')
def login():
    j=fields('email','password'); limited('login:'+j['email'].lower())
    with db() as c: u=c.execute('SELECT * FROM users WHERE email=?',(j['email'].strip().lower(),)).fetchone()
    if not u or not check_password_hash(u['password'],j['password']): return jsonify(error='E-Mail oder Passwort ist nicht korrekt.'),400
    if j.get('portal') is not None and {'owner':'member','management':'management','admin':'admin'}.get(j['portal'])!=u['role']:return jsonify(error='Anmeldung für diesen Eingang nicht möglich. Bitte den passenden Zugang wählen.'),400
    session.clear(); session['uid']=u['id']; session['csrf']=secrets.token_urlsafe(32); session.permanent=True; session['credential']=hashlib.sha256(u['password'].encode()).hexdigest()
    return jsonify(ok=True)

@app.post('/api/logout')
def logout(): session.clear(); return jsonify(ok=True)

@app.post('/api/register')
def register():
    j=fields('name','email','address','password'); limited('register',8,3600)
    if len(j['password'])<12 or len(j['password'])>256: abort(400,description='Das Passwort muss 12 bis 256 Zeichen haben.')
    if '@' not in j['email'] or len(j['email'])>254: abort(400,description='Bitte gültige E-Mail eingeben.')
    if max(len(j[k]) for k in ['name','address'])>300: abort(400,description='Name oder Adresse zu lang.')
    with db() as c:
        try:
            c.execute('INSERT INTO users(name,email,address,password,created) VALUES(?,?,?,?,?)',(j['name'].strip(),j['email'].strip().lower(),j['address'].strip(),generate_password_hash(j['password']),now()))
            audit(c,'registration','Konto wartet auf Eigentümerprüfung')
        except sqlite3.IntegrityError: pass
    return jsonify(message='Anfrage aufgenommen. Falls die Adresse noch nicht registriert ist, prüft die Administration nun deine Zuordnung. Eine Anmeldung ist nach Freigabe möglich.')

@app.post('/api/forgot')
def forgot():
    j=fields('email'); limited('forgot',5,3600)
    if not os.environ.get('SMTP_HOST'): return jsonify(error='Passwortversand ist noch nicht eingerichtet. Bitte Administration kontaktieren.'),503
    with db() as c:
        u=c.execute('SELECT * FROM users WHERE email=?',(j['email'].strip().lower(),)).fetchone()
        if u:
            token=secrets.token_urlsafe(40); expiry=(datetime.now(timezone.utc)+timedelta(minutes=30)).isoformat(timespec='seconds')
            c.execute('INSERT INTO resets(user_id,token_hash,expires) VALUES(?,?,?)',(u['id'],hashlib.sha256(token.encode()).hexdigest(),expiry))
            link=os.environ['PUBLIC_URL'].rstrip('/')+'/?reset='+token
            msg=EmailMessage(); msg['Subject']='Hauskreis 24 · Passwort zurücksetzen'; msg['From']=os.environ['MAIL_FROM']; msg['To']=u['email']; msg.set_content(f'Hallo {u["name"]},\n\nSetze dein Passwort innerhalb von 30 Minuten zurück:\n{link}\n\nFalls du dies nicht angefordert hast, ignoriere diese Nachricht.')
            try:
                with smtplib.SMTP(os.environ['SMTP_HOST'],int(os.environ.get('SMTP_PORT','587')),timeout=15) as smtp:
                    smtp.starttls()
                    if os.environ.get('SMTP_USER'): smtp.login(os.environ['SMTP_USER'],os.environ['SMTP_PASSWORD'])
                    smtp.send_message(msg)
            except Exception:
                app.logger.exception('SMTP-Versand fehlgeschlagen')
                return jsonify(error='E-Mail-Dienst momentan nicht erreichbar. Bitte Administration kontaktieren.'),503
    return jsonify(message='Wenn die Adresse registriert ist, erhältst du einen Link. Er ist 30 Minuten gültig.')

@app.post('/api/reset')
def reset():
    j=fields('token','password'); limited('reset',10,3600)
    if not (12 if PREVIEW else 14)<=len(j['password'])<=256: abort(400,description='Passwort muss im Echtbetrieb 14 bis 256 Zeichen haben.')
    with db() as c:
        c.execute('BEGIN IMMEDIATE')
        r=c.execute('SELECT * FROM resets WHERE token_hash=? AND used=0 AND expires>?',(hashlib.sha256(j['token'].encode()).hexdigest(),now())).fetchone()
        if not r: abort(400,description='Link ungültig oder abgelaufen.')
        c.execute('UPDATE users SET password=? WHERE id=?',(generate_password_hash(j['password']),r['user_id']))
        c.execute('UPDATE resets SET used=1 WHERE user_id=?',(r['user_id'],))
        if app.extensions.get('access_check'):
            c.execute('DELETE FROM access_sessions WHERE user_id=?',(r['user_id'],));c.execute('UPDATE access_otps SET used=1 WHERE user_id=?',(r['user_id'],))
        audit(c,'password_reset',str(r['user_id']))
    session.clear(); return jsonify(message='Passwort geändert. Du kannst dich jetzt anmelden.')

def poll_data(c,p,u):
    p=dict(p); electorate=json.loads(p['electorate']); p['eligible']=len(electorate)
    vs=rows(c,'SELECT choice,COUNT(*) AS n FROM votes WHERE poll_id=? GROUP BY choice',(p['id'],)); counts={x['choice']:x['n'] for x in vs}
    p['counts']={k:counts.get(k,0) for k in ['yes','no','abstain']}; p['total']=sum(counts.values())
    p['expired']=p['deadline']<=now()
    v=c.execute('SELECT choice FROM votes WHERE poll_id=? AND owner_id=?',(p['id'],u['owner_id'])).fetchone(); p['my_vote']=v['choice'] if v else None
    simple=p['kind']=='opinion' and p.get('voting_mode')=='owners'
    eligible_account=(u['role'] in ['admin','member'] and u['approved'] and u['owner_id'] is not None) if simple else u['can_vote']
    p['can_vote']=bool(eligible_account and any(x['id']==u['owner_id'] for x in electorate) and not p.get('deleted_at') and p['status']=='open' and not p['expired'])
    p['can_close']=bool(not p.get('deleted_at') and p['status']=='open' and u['role'] in ['admin','member'] and (p['kind']!='formal' or p['expired']))
    p.pop('electorate',None); return p

@app.get('/api/state')
@auth()
def state():
    u=request.user
    if u['role']=='management':
        with db() as c:
            docs=[d for d in rows(c,'SELECT * FROM documents ORDER BY id DESC') if visible(d,u)]
            docs=app.extensions['personal_plan_filter'](c,docs)
            hub=app.extensions['invoice_state'](c,u)
        return jsonify(polls=[],topics=[],documents=docs,members=[],owners=[],audit=[],verified=0,property={'units':[],'records':[],'allocations':[],'statements':[],'financials':[]},general=None,comparison={'values':[]},evidence={'entries':[]},finance_documents=[],housing_structure=None,invoice_hub=hub)
    with db() as c:
        housing_structure=app.extensions['ensure_housing_layout'](c,u) if app.extensions.get('ensure_housing_layout') else None
        if app.extensions.get('promote_private_documents'):app.extensions['promote_private_documents'](c,u)
        polls=[poll_data(c,p,u) for p in c.execute('SELECT * FROM polls WHERE deleted_at IS NULL ORDER BY id DESC')]
        topics=rows(c,'SELECT t.*,u.name,(SELECT COUNT(*) FROM comments WHERE topic_id=t.id) AS replies FROM topics t JOIN users u ON t.user_id=u.id ORDER BY t.id DESC')
        docs=[d for d in rows(c,'SELECT * FROM documents ORDER BY id DESC') if visible(d,u)]
        docs=app.extensions['personal_plan_filter'](c,docs)
        members=rows(c,'SELECT id,name,email,address,role,approved,owner_id,can_vote,created FROM users ORDER BY approved,name') if u['role']=='admin' else rows(c,'SELECT id,name,role FROM users WHERE approved=1 ORDER BY name')
        owners=rows(c,'SELECT * FROM owners WHERE id NOT IN (SELECT owner_id FROM retired_owners) ORDER BY id') if u['role']=='admin' else []
        logs=rows(c,'SELECT a.*,u.name FROM audit a LEFT JOIN users u ON a.user_id=u.id ORDER BY a.id DESC LIMIT 80') if u['role']=='admin' else []
        n=c.execute('SELECT COUNT(*) FROM owners WHERE verified=1 AND id NOT IN (SELECT owner_id FROM retired_owners)').fetchone()[0]
        prop=property_state(c,u)
        prop.update(housing_state(c,prop,u))
        general=general_state()
        compare_context=comparison_context(c,u,prop,docs,general)
        visible_ids={d['id'] for d in docs}
        finance_documents=[dict(r) for r in c.execute("SELECT d.id,MAX(h.created) AS confirmed_at,MAX(h.year) AS imported_year FROM documents d LEFT JOIN pdf_import_history h ON h.document_id=d.id GROUP BY d.id") if r['id'] in visible_ids] if u['role'] in ['admin','member'] else []
        evidence=app.extensions['evidence_state'](c,u) if app.extensions.get('evidence_state') else None
        invoice_hub=app.extensions['invoice_state'](c,u)
    return jsonify(polls=polls,topics=topics,documents=docs,members=members,owners=owners,audit=logs,verified=n,property=prop,general=general,comparison=compare_context,evidence=evidence,finance_documents=finance_documents,housing_structure=housing_structure,invoice_hub=invoice_hub)

@app.post('/api/polls')
@auth()
def create_poll():
    if request.user['role'] not in ['admin','member']:abort(403)
    j=fields('title','deadline','kind')
    if not isinstance(j.get('body',''),str):abort(400,description='Beschreibung bitte als Text eingeben.')
    if j['kind']=='opinion' and not j.get('body','').strip():j['body']=j['title'].strip()
    if not j.get('body','').strip():abort(400,description='Bitte vollständigen Antrag eingeben.')
    limited('poll-create-'+str(request.user['id']),10,3600)
    if len(j['title'])>180 or len(j['body'])>20000: abort(400,description='Titel oder Antrag ist zu lang.')
    if j['kind'] not in ['opinion','formal']: abort(400,description='Ungültiger Verfahrenstyp.')
    try: deadline=datetime.fromisoformat(j['deadline']).astimezone(timezone.utc).isoformat(timespec='seconds')
    except (ValueError,TypeError,OverflowError): abort(400,description='Ungültiges Datum.')
    if deadline<=now(): abort(400,description='Die Frist muss in der Zukunft liegen.')
    with db() as c:
        c.execute('BEGIN IMMEDIATE')
        if j['kind']=='opinion':
            # One party, not one account. A contact entry alone is never an invitation.
            owners=rows(c,"""SELECT o.* FROM owners o WHERE o.id NOT IN (SELECT owner_id FROM retired_owners)
                AND EXISTS (SELECT 1 FROM users u WHERE u.owner_id=o.id AND u.approved=1
                AND u.id NOT IN (SELECT user_id FROM account_deletions)
                AND (u.role='admin' OR (u.role='member' AND (? OR
                EXISTS(SELECT 1 FROM owner_access a WHERE a.owner_id=o.id AND lower(a.email)=lower(u.email) AND a.active=1) OR
                EXISTS(SELECT 1 FROM offline_owners f WHERE f.user_id=u.id AND f.owner_id=o.id AND f.active=1))))) ORDER BY o.id""",(int(PREVIEW),))
            if not owners:abort(400,description='Noch keine freigeschaltete Eigentümerpartei mit aktivem Konto vorhanden. Bitte Kontozuordnung prüfen; formelle Stimmrechte sind für Meinungsbilder nicht nötig.')
        else:
            owners=rows(c,'SELECT * FROM owners WHERE verified=1 AND id NOT IN (SELECT owner_id FROM retired_owners) ORDER BY id')
            if not owners: abort(400,description='Bitte zuerst geprüfte Stimmrechtseinheiten anlegen.')
        if j['kind']=='formal':
            if PREVIEW: abort(400,description='Formelle Verfahren sind in der öffentlichen Vorschau gesperrt. Nutze ein Meinungsbild.')
            if j.get('attest') is not True or not isinstance(j.get('register_note'),str) or not 1<=len(j['register_note'].strip())<=5000: abort(400,description='Vollständiges Verzeichnis und geprüfte Rechtsgrundlage bitte bestätigen und dokumentieren.')
            expected=int(c.execute("SELECT value FROM settings WHERE key='expected_owners'").fetchone()[0])
            if len(owners)!=expected: abort(400,description='Geprüfte Stimmrechtseinheiten stimmen nicht mit der Sollzahl überein.')
            for o in owners:
                if c.execute('SELECT COUNT(*) FROM users WHERE owner_id=? AND can_vote=1 AND approved=1',(o['id'],)).fetchone()[0]!=1: abort(400,description='Jede Einheit benötigt genau ein freigegebenes, dokumentiert berechtigtes Stimmkonto.')
        cur=c.execute('INSERT INTO polls(title,body,kind,deadline,created,created_by,electorate,register_note,voting_mode) VALUES(?,?,?,?,?,?,?,?,?)',(j['title'].strip(),j['body'].strip(),j['kind'],deadline,now(),request.user['id'],json.dumps(owners,ensure_ascii=False),j.get('register_note','') if j['kind']=='formal' else '', 'owners' if j['kind']=='opinion' else 'verified'))
        audit(c,'poll_created',f'{cur.lastrowid}: {j["title"]}')
    return jsonify(ok=True,id=cur.lastrowid)

@app.post('/api/polls/<int:pid>/vote')
@auth()
def vote(pid):
    j=fields('choice'); u=request.user
    if j['choice'] not in ['yes','no','abstain']: abort(400,description='Ungültige Stimme.')
    with db() as c:
        c.execute('BEGIN IMMEDIATE')
        p=c.execute('SELECT * FROM polls WHERE id=?',(pid,)).fetchone()
        if not p or p['deleted_at']: abort(404)
        d=poll_data(c,p,u)
        if not d['can_vote']: abort(400,description='Derzeit keine Stimmberechtigung oder Frist abgelaufen.')
        if d['my_vote']: abort(400,description='Deine Stimme wurde bereits verbindlich gespeichert. Keine Änderung über die App; bitte Administration kontaktieren.')
        if not j.get('confirm'): abort(400,description='Bitte die Stimmerklärung bestätigen.')
        declaration=f'{u["name"]}, {u["address"]}: Ich erkläre zum unveränderten Antrag „{p["title"]}“ meine Stimme: '+{'yes':'Ja','no':'Nein','abstain':'Enthaltung'}[j['choice']]+'.'
        if p['kind']=='opinion' and p['voting_mode']=='owners':declaration=f'{u["name"]}: Unverbindliche Antwort meiner Eigentümerpartei auf „{p["title"]}“: '+{'yes':'Ja','no':'Nein','abstain':'Enthaltung'}[j['choice']]+'. Kein WEG-Beschluss.'
        c.execute('INSERT INTO votes(poll_id,owner_id,user_id,choice,declaration,created) VALUES(?,?,?,?,?,?)',(pid,u['owner_id'],u['id'],j['choice'],declaration,now()))
        audit(c,'vote_cast',f'Verfahren {pid}, Stimmrechtseinheit {u["owner_id"]}')
    return jsonify(ok=True)

@app.post('/api/polls/<int:pid>/close')
@auth()
def close_poll(pid):
    with db() as c:
        c.execute('BEGIN IMMEDIATE'); p=c.execute('SELECT * FROM polls WHERE id=?',(pid,)).fetchone()
        if not p or p['deleted_at']: abort(404)
        if request.user['role'] not in ['admin','member']:abort(403)
        if p['status']!='open': abort(400,description='Bereits abgeschlossen.')
        if p['kind']=='formal' and p['deadline']>now(): abort(400,description='Ein formelles Verfahren kann erst nach Fristende abgeschlossen werden.')
        c.execute("UPDATE polls SET status='closed',closed=? WHERE id=?",(now(),pid)); audit(c,'poll_closed',str(pid))
    return jsonify(ok=True)

@app.post('/api/polls/<int:pid>/delete')
@auth(True)
def delete_poll(pid):
    j=request.get_json(silent=True)
    if not isinstance(j,dict) or j.get('confirm') is not True:abort(400,description='Bitte das Löschen ausdrücklich bestätigen.')
    reason=j.get('reason')
    if not isinstance(reason,str) or not 5<=len(reason.strip())<=1000:abort(400,description='Bitte einen Löschgrund mit 5 bis 1000 Zeichen angeben.')
    if PREVIEW:abort(403,description='Löschen ist in der öffentlichen Vorschau gesperrt.')
    with db() as c:
        c.execute('BEGIN IMMEDIATE')
        p=c.execute('SELECT * FROM polls WHERE id=?',(pid,)).fetchone()
        if not p:abort(404)
        if p['deleted_at']:return jsonify(ok=True,already_deleted=True)
        c.execute('UPDATE polls SET deleted_at=?,deleted_by=?,delete_reason=? WHERE id=?',(now(),request.user['id'],reason.strip(),pid))
        audit(c,'poll_deleted',f'Verfahren {pid}; bisheriger Status {p["status"]}; Daten und Stimmen im Adminarchiv erhalten')
    return jsonify(ok=True)

@app.get('/api/admin/polls/deleted')
@auth(True)
def deleted_polls():
    with db() as c:
        items=rows(c,'SELECT id,title,kind,status,deleted_at,deleted_by,delete_reason FROM polls WHERE deleted_at IS NOT NULL ORDER BY deleted_at DESC,id DESC')
    return jsonify(polls=items)

def pdf_doc(title,blocks):
    buf=io.BytesIO(); styles=getSampleStyleSheet(); styles['Title'].textColor=colors.HexColor('#153e37'); styles['BodyText'].leading=15
    story=[Paragraph(escape(title),styles['Title']),Spacer(1,18)]
    for heading,text in blocks:
        if heading: story.extend([Paragraph(escape(heading),styles['Heading2']),Spacer(1,5)])
        story.extend([Paragraph(escape(str(text)).replace('\n','<br/>'),styles['BodyText']),Spacer(1,12)])
    def footer(can,doc):
        can.setFont('Helvetica',8); can.setFillColor(colors.grey); can.drawString(44,25,'HAUSKREIS · Dokumentation, keine Rechtswirksamkeitsbestätigung'); can.drawRightString(A4[0]-44,25,f'Seite {doc.page}')
    SimpleDocTemplate(buf,pagesize=A4,rightMargin=44,leftMargin=44,topMargin=42,bottomMargin=50,title=title).build(story,onFirstPage=footer,onLaterPages=footer)
    buf.seek(0); return buf

@app.get('/api/polls/<int:pid>/report')
@auth('content')
def report(pid):
    with db() as c:
        p=c.execute('SELECT * FROM polls WHERE id=?',(pid,)).fetchone()
        if not p: abort(404)
        if p['deleted_at'] and request.user['role']!='admin':abort(404)
        d=poll_data(c,p,request.user); vs=rows(c,'SELECT v.*,u.name FROM votes v JOIN users u ON v.user_id=u.id WHERE poll_id=? ORDER BY v.created',(pid,)); settings={r['key']:r['value'] for r in c.execute('SELECT * FROM settings')}
        audit(c,'report_export',str(pid))
    labels={'yes':'Ja','no':'Nein','abstain':'Enthaltung'}
    status='Abgeschlossen' if p['status']=='closed' else 'ZWISCHENSTAND – Verfahren noch nicht abgeschlossen'
    result='Unverbindliches Meinungsbild – kein WEG-Beschluss.' if p['kind']=='opinion' else ('Alle im eingefrorenen Verzeichnis geführten Stimmrechtseinheiten haben mit Ja gestimmt. Rechtsprüfung und ordnungsgemäße Feststellung/Bekanntgabe bleiben erforderlich.' if d['counts']['yes']==d['eligible'] else 'Allzustimmung nach dem hinterlegten Verzeichnis nicht erreicht. Kein positives Beschlussergebnis durch die App festgestellt.')
    blocks=[('',('ÖFFENTLICHE VORSCHAU · FIKTIVE TESTDATEN\n' if PREVIEW else '')+settings['name']+'\n'+settings['address']),('Verfahrensdaten',f'Nr. HK-{pid:04d} · {status}\nExport: {now()} (UTC)\nFrist: {p["deadline"]} (UTC)\nVerfahren: '+('Meinungsbild' if p['kind']=='opinion' else 'Umlaufverfahren / Allzustimmung – rechtlich zu prüfen')),('Unveränderter Antrag',p['body']),('Zählung',f'{"Eigentümerparteien" if p["voting_mode"]=="owners" else "Stimmrechtseinheiten"}: {d["eligible"]}\nAbgegeben: {d["total"]} · Offen: {d["eligible"]-d["total"]}\nJa: {d["counts"]["yes"]} · Nein: {d["counts"]["no"]} · Enthaltung: {d["counts"]["abstain"]}'),('Einordnung',result),('Prüfvermerk',p['register_note'] or 'Nicht hinterlegt. Für ein Meinungsbild nicht erforderlich.'),('Wichtiger Hinweis','Dieser Bericht ist keine Garantie eines wirksamen Beschlusses und kein Ersatz für eine ordnungsgemäße Niederschrift, Beschluss-Sammlung oder erforderliche Unterschriften. Teilungserklärung, Identität, Stimmrecht, Zugang/Textform, Vollmachten, Stimmverbote sowie Feststellung und Bekanntgabe sind gesondert zu prüfen. Abberufung und Verwaltervertrag sind getrennt zu behandeln. Vertraulich: enthält personenbezogene Daten.')]
    if p['deleted_at']:
        blocks.insert(0,('GELÖSCHT / ZURÜCKGEZOGEN – ADMINARCHIV',f'Entfernt am {p["deleted_at"]} (UTC) durch Konto {p["deleted_by"]}. Grund: {p["delete_reason"]}. Historischer Nachweis, keine Freigabe oder Aufhebung eines Beschlusses.'))
        blocks=[(heading,'Historischer Stimmenstand einer entfernten Abstimmung. Kein aktives Ergebnis durch die App festgestellt.' if heading=='Einordnung' else value) for heading,value in blocks]
    blocks.append(('Teilnehmerkreis beim Start' if p['voting_mode']=='owners' else 'Eingefrorenes Stimmrechtsverzeichnis','\n'.join(f'{o["id"]}: {o["label"]} · {o["address"]} · {o["house"]} · Einheiten {o["units"]}' for o in json.loads(p['electorate']))))
    for v in vs: blocks.append((f'Stimme {v["id"]} · {labels[v["choice"]]}',v['declaration']+'\nZeitpunkt: '+v['created']+' (UTC)'))
    return send_file(pdf_doc('Ergebnisdokumentation · '+p['title'],blocks),mimetype='application/pdf',as_attachment=True,download_name=f'Hauskreis 24-Ergebnis-{pid}.pdf')

@app.get('/api/polls/<int:pid>/receipt')
@auth()
def receipt(pid):
    with db() as c:
        v=c.execute('SELECT * FROM votes WHERE poll_id=? AND user_id=?',(pid,request.user['id'])).fetchone(); p=c.execute('SELECT * FROM polls WHERE id=?',(pid,)).fetchone()
        if not v or not p: abort(404)
    blocks=[('', 'VORSCHAU · FIKTIVE DATEN' if PREVIEW else 'Persönliche Stimmerklärung'),('Antrag',p['title']+'\n'+p['body']),('Erklärung',v['declaration']),('Nachweis',f'Verfahren HK-{pid:04d} · Stimme {v["id"]}\nZeitpunkt: {v["created"]} (UTC)\nAntrag SHA-256: '+hashlib.sha256(p['body'].encode()).hexdigest()),('Hinweis','Diese speicherbare Erklärung bestätigt ausschließlich die in der App hinterlegte Stimmabgabe, nicht die Rechtswirksamkeit eines Beschlusses.')]
    return send_file(pdf_doc('Ihre Stimmerklärung',blocks),mimetype='application/pdf',as_attachment=True,download_name=f'Stimmerklaerung-{pid}.pdf')

@app.get('/api/topics')
@auth()
def topic_list():
    with db() as c:return jsonify(topics=rows(c,'SELECT t.*,u.name,(SELECT COUNT(*) FROM comments WHERE topic_id=t.id) AS replies FROM topics t JOIN users u ON t.user_id=u.id ORDER BY t.id DESC'))

@app.post('/api/topics')
@auth()
def topic_create():
    j=fields('title','body')
    if len(j['title'])>180 or len(j['body'])>12000: abort(400,description='Beitrag zu lang.')
    with db() as c: cur=c.execute('INSERT INTO topics(title,body,user_id,created) VALUES(?,?,?,?)',(j['title'].strip(),j['body'].strip(),request.user['id'],now())); audit(c,'topic_created',j['title'])
    return jsonify(ok=True,id=cur.lastrowid)

@app.get('/api/topics/<int:tid>')
@auth()
def topic_get(tid):
    with db() as c:
        c.execute('BEGIN')  # One snapshot for displayed messages and the read cursor.
        t=c.execute('SELECT t.*,u.name FROM topics t JOIN users u ON t.user_id=u.id WHERE t.id=?',(tid,)).fetchone()
        if not t: abort(404)
        comments=rows(c,'SELECT c.*,u.name,EXISTS(SELECT 1 FROM chat_audio a WHERE a.comment_id=c.id) AS has_audio FROM comments c JOIN users u ON c.user_id=u.id WHERE topic_id=? ORDER BY c.id',(tid,))
        read_cursor=c.execute('SELECT COALESCE(MAX(seq),0) FROM chat_notice_events WHERE topic_id=?',(tid,)).fetchone()[0]
    return jsonify(topic=dict(t),comments=comments,read_cursor=read_cursor)

@app.post('/api/topics/<int:tid>/comments')
@auth()
def comment(tid):
    j=fields('body')
    if len(j['body'])>10000: abort(400,description='Kommentar zu lang.')
    nonce=j.get('client_nonce')
    if nonce is not None and (not isinstance(nonce,str) or not re.fullmatch(r'[A-Za-z0-9_-]{12,100}',nonce)):abort(400,description='Ungueltige Nachrichtenkennung.')
    with db() as c:
        c.execute('BEGIN IMMEDIATE')
        if not c.execute('SELECT id FROM topics WHERE id=?',(tid,)).fetchone(): abort(404)
        if nonce:
            old=c.execute('SELECT id,body,topic_id FROM comments WHERE user_id=? AND client_nonce=?',(request.user['id'],nonce)).fetchone()
            if old:
                if old['body']!=j['body'].strip() or old['topic_id']!=tid:abort(409,description='Nachrichtenkennung bereits anders verwendet.')
                return jsonify(ok=True,id=old['id'],duplicate=True)
        cur=c.execute('INSERT INTO comments(topic_id,body,user_id,created,client_nonce) VALUES(?,?,?,?,?)',(tid,j['body'].strip(),request.user['id'],now(),nonce)); audit(c,'comment_created',str(tid))
    return jsonify(ok=True,id=cur.lastrowid)

@app.post('/api/topics/<int:tid>/delete')
@auth()
def topic_delete(tid):
    if (request.get_json(silent=True) or {}).get('confirm') is not True:abort(400,description='Thema und Antworten ausdruecklich zum Loeschen bestaetigen.')
    with db() as c:
        c.execute('BEGIN IMMEDIATE')
        topic=c.execute('SELECT user_id FROM topics WHERE id=?',(tid,)).fetchone()
        if not topic:abort(404)
        if request.user['role']!='admin':abort(403,description='Themen und Antworten dürfen nur durch die Administration gelöscht werden.')
        count=c.execute('SELECT count(*) FROM comments WHERE topic_id=?',(tid,)).fetchone()[0]
        c.execute('DELETE FROM chat_audio WHERE comment_id IN (SELECT id FROM comments WHERE topic_id=?)',(tid,));c.execute('DELETE FROM comments WHERE topic_id=?',(tid,));c.execute('DELETE FROM topics WHERE id=?',(tid,))
        audit(c,'topic_deleted',f'Thema {tid}; {count} Antworten entfernt; keine Nachrichtentexte im Loeschprotokoll.')
    return jsonify(ok=True)

def visible(d,u): return property_document_access(d,u)

@app.post('/api/documents')
@auth()
def upload():
    limited('upload:'+str(request.user['id']),30,3600)
    f=request.files.get('file'); audience=request.form.get('audience','all')
    if not f or not f.filename: abort(400,description='Bitte eine Datei auswählen.')
    name=secure_filename(f.filename)
    if not name or Path(name).suffix.lower() not in ['.pdf','.txt','.csv','.xlsx','.docx','.png','.jpg','.jpeg']: abort(400,description='Erlaubt: PDF, TXT, CSV, XLSX, DOCX, PNG und JPG.')
    head=f.stream.read(12);f.stream.seek(0);suffix=Path(name).suffix.lower()
    signatures={'.pdf':b'%PDF-','.png':b'\x89PNG\r\n\x1a\n','.jpg':b'\xff\xd8\xff','.jpeg':b'\xff\xd8\xff','.xlsx':b'PK\x03\x04','.docx':b'PK\x03\x04'}
    if suffix in signatures and not head.startswith(signatures[suffix]):abort(400,description='Dateiinhalt passt nicht zum angegebenen Dateityp.')
    intake=app.extensions['invoice_upload_validate'](f)
    if request.user['role']=='management' and request.form.get('privacy_checked')!='on':abort(400,description='Gemeinschaftsfreigabe und Schwärzungen bitte bestätigen.')
    try: recipients=[int(x) for x in json.loads(request.form.get('recipients','[]'))]
    except (ValueError,TypeError): abort(400,description='Ungültige Empfänger.')
    if audience not in ['all','selected','unit']: abort(400,description='Bitte gültige Freigabe und Empfänger wählen.')
    sha=hashlib.sha256(f.read()).hexdigest();f.stream.seek(0)
    with db() as c:
        c.execute('BEGIN IMMEDIATE')
        unit_id,record_id,document_year,category,audience,recipients=property_upload_metadata(c,audience,recipients)
        app.extensions['personal_plan_upload_guard'](c,unit_id,document_year,category,f)
        if audience=='all' and request.form.get('privacy_checked')!='on':abort(400,description='Gemeinschaftsfreigabe und erforderliche Schwärzungen bitte bestätigen. Keine persönlichen Angaben öffentlich teilen.')
        if c.execute('SELECT sha256 FROM document_fingerprints WHERE sha256=?',(sha,)).fetchone():return jsonify(error='Diese Datei ist bereits hinterlegt. Keine zweite Kopie gespeichert. Bestehende Freigaben bleiben unverändert.'),409
        if audience=='unit' and unit_id is None: abort(400,description='Bitte eine Wohnung zuordnen.')
        if audience=='selected' and not recipients: abort(400,description='Bitte Empfänger wählen.')
        ids={r['id'] for r in c.execute('SELECT id FROM users WHERE approved=1')}
        if not set(recipients).issubset(ids): abort(400,description='Unbekannte Empfänger.')
        stored=secrets.token_hex(24)+Path(name).suffix.lower(); f.save(UPLOAD/stored)
        cur=c.execute('INSERT INTO documents(name,stored,size,audience,recipients,created,user_id,unit_id,record_id,document_year,category) VALUES(?,?,?,?,?,?,?,?,?,?,?)',(name,stored,(UPLOAD/stored).stat().st_size,audience,json.dumps(recipients),now(),request.user['id'],unit_id,record_id,document_year,category));c.execute('INSERT INTO document_fingerprints VALUES(?,?)',(sha,cur.lastrowid)); audit(c,'document_shared',name+' / '+audience)
        if intake is not None:c.execute('INSERT INTO invoice_intake(document_id,amount_cents,supplier,reference) VALUES(?,?,?,?)',(cur.lastrowid,*intake))
    return jsonify(ok=True,id=cur.lastrowid,needs_finance_review=Path(name).suffix.lower()=='.pdf' and category!='invoice',invoice=category=='invoice')

@app.get('/api/documents/<int:did>/download')
@auth()
def download(did):
    with db() as c:
        d=c.execute('SELECT * FROM documents WHERE id=?',(did,)).fetchone()
        if not d: abort(404)
        if not visible(d,request.user): abort(403)
        audit(c,'document_download',str(did))
    return send_file(UPLOAD/d['stored'],as_attachment=True,download_name=d['name'])

@app.get('/api/documents/<int:did>/view')
@auth()
def document_view(did):
    with db() as c:
        d=c.execute('SELECT * FROM documents WHERE id=?',(did,)).fetchone()
        if not d:abort(404)
        if not visible(d,request.user):abort(403)
        suffix=Path(d['name']).suffix.lower()
        types={'.pdf':'application/pdf','.txt':'text/plain'}
        if suffix not in types:abort(400,description='Für diesen Dateityp bitte den Download verwenden.')
        audit(c,'document_view',str(did))
    response=send_file(UPLOAD/d['stored'],mimetype=types[suffix],as_attachment=False,download_name=d['name'])
    response.headers['X-Content-Type-Options']='nosniff'
    return response

@app.post('/api/admin/owners')
@auth(True)
def add_owner():
    j=fields('label','house','units')
    try: email=email_value(j.get('email',''))
    except ValueError as e:abort(400,description=str(e))
    if PREVIEW and email and not email.lower().endswith(('.test','.invalid','@example.com','@example.org')):abort(400,description='In der öffentlichen Vorschau nur fiktive Testadressen verwenden.')
    for k in ['label','house','units','address']:
        if not isinstance(j.get(k,''),str) or len(j.get(k,''))>500:abort(400,description='Ungültige Kontaktdaten.')
    with db() as c:
        cur=c.execute('INSERT INTO owners(label,address,house,units,verified,email) VALUES(?,?,?,?,?,?)',(j['label'],j.get('address',''),j['house'],j['units'],int(bool(j.get('verified'))),email)); audit(c,'owner_added',f'Partei {cur.lastrowid}')
        oid=cur.lastrowid
    return jsonify(ok=True,id=oid)

@app.post('/api/admin/users/<int:uid>')
@auth(True)
def approve(uid):
    j=request.get_json() or {}; oid=j.get('owner_id'); can=bool(j.get('can_vote'))
    with db() as c:
        c.execute('BEGIN IMMEDIATE')
        if not c.execute('SELECT id FROM users WHERE id=?',(uid,)).fetchone(): abort(404)
        if oid and not c.execute('SELECT id FROM owners WHERE id=? AND id NOT IN (SELECT owner_id FROM retired_owners)',(oid,)).fetchone(): abort(400,description='Ungültige Stimmrechtseinheit.')
        if can and not oid: abort(400,description='Für Stimmabgabe ist eine Stimmrechtseinheit erforderlich.')
        if can and c.execute('SELECT id FROM users WHERE owner_id=? AND can_vote=1 AND id!=?',(oid,uid)).fetchone(): abort(400,description='Diese Einheit hat bereits ein Stimmkonto. Gemeinsames Eigentum darf nur einheitlich abstimmen.')
        if c.execute("SELECT id FROM polls WHERE kind='formal' AND status='open' AND deleted_at IS NULL").fetchone(): abort(400,description='Stimmkonten während laufender formeller Verfahren gesperrt.')
        c.execute('UPDATE users SET approved=1,owner_id=?,can_vote=? WHERE id=?',(oid,int(can),uid)); audit(c,'user_approved',f'Konto {uid}, Einheit {oid}, Stimmkonto {can}')
    return jsonify(ok=True)

@app.post('/api/settings')
@auth(True)
def settings_update():
    j=fields('name','address','units','expected_owners')
    for k in ['units','expected_owners']:
        try:
            if not 1<=int(j[k])<=10000: raise ValueError()
        except ValueError: abort(400,description='Bitte gültige Anzahl eingeben.')
    with db() as c:
        for k in ['name','address','units','expected_owners']: c.execute('UPDATE settings SET value=? WHERE key=?',(j[k][:300],k))
        audit(c,'settings_updated','Gemeinschaftsdaten aktualisiert')
    return jsonify(ok=True)

@app.get('/api/admin/audit.csv')
@auth(True)
def audit_export():
    import csv
    with db() as c: data=rows(c,'SELECT * FROM audit ORDER BY id')
    b=io.StringIO(); w=csv.writer(b); w.writerow(['ID','Konto','Aktion','Detail','UTC'])
    for r in data: w.writerow([r['id'],r['user_id'],r['action'],("'" if r['detail'][:1] in '=+-@' else '')+r['detail'],r['created']])
    return send_file(io.BytesIO(('\ufeff'+b.getvalue()).encode('utf-8')),mimetype='text/csv',as_attachment=True,download_name='Hauskreis 24-Aktivitaeten.csv')

init()
from property_module import install as install_property
property_state,property_document_access,property_upload_metadata=install_property(app,db,auth,fields,rows,audit,now,pdf_doc,PREVIEW,UPLOAD)
app.extensions['content_document_access']=property_document_access
from contacts_module import install_contacts, email_value
install_contacts(app,db,auth,audit,now,PREVIEW)
from general_module import install_general
general_state=install_general(app,db,auth,audit,now,pdf_doc,DATA)
from housing_module import install_housing
housing_state,housing_report_blocks=install_housing(app,db,auth,audit,now,PREVIEW)
app.extensions['housing_report_blocks']=housing_report_blocks
from comparison_module import install_comparison
comparison_context=install_comparison(app,db,auth,audit,now,PREVIEW,general_state)
from pdf_import_module import install_pdf_import
install_pdf_import(app,db,auth,audit,now,PREVIEW,UPLOAD)

from document_control import install_document_control
install_document_control(app,db,auth,audit,now,UPLOAD)

from secure_access import install_secure_access
install_secure_access(app,db,auth,audit,now,PREVIEW)

from evidence_module import install_evidence
install_evidence(app,db,auth,audit,now,DATA,property_document_access)

from invoice_portal import install_invoice_portal
install_invoice_portal(app,db,auth,audit,now,general_state,property_document_access)

from premium_refinement import install_refinement
install_refinement(app,db,auth,audit,now,PREVIEW,limited)

from waste_module import install_waste
install_waste(app,auth)

from mailbox_module import install_mailboxes
install_mailboxes(app,db,auth,audit,now,PREVIEW,limited)

from personal_plan_module import install_personal_plans
install_personal_plans(app,db,auth,audit,now,PREVIEW,limited,UPLOAD,property_document_access)

from access_csv_module import install_access_csv
install_access_csv(app,db,auth,audit,now,PREVIEW,limited)

from header_module import install_header
install_header(app,db,auth)

from notice_module import install_notices
install_notices(app,db,auth,audit,now,PREVIEW,limited)

from legal_module import install_legal
install_legal(app)

@app.get('/healthz')
def healthz():return jsonify(status='ok')

if __name__=='__main__': app.run(host='0.0.0.0',port=int(os.environ.get('PORT',3000)),debug=False)
