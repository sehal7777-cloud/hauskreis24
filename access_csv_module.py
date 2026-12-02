"""Admin CSV -> existing owner matching -> one reviewed access grant. Never create accounts."""
import csv,io,re,json,time,secrets,hashlib,hmac,base64,unicodedata
from flask import request,jsonify,abort
from cryptography.fernet import Fernet,InvalidToken
from contacts_module import email_value

def install_access_csv(app,db,auth,audit,now,preview,limited):
    key=app.secret_key.encode() if isinstance(app.secret_key,str) else app.secret_key
    cipher=Fernet(base64.urlsafe_b64encode(hmac.new(key,b'hauskreis-access-csv-v1',hashlib.sha256).digest()))
    with db() as c:c.executescript('''CREATE TABLE IF NOT EXISTS access_csv_previews(token TEXT PRIMARY KEY,user_id INTEGER NOT NULL,payload TEXT NOT NULL,expires REAL NOT NULL,used INTEGER NOT NULL DEFAULT 0);
CREATE TRIGGER IF NOT EXISTS access_csv_admin_deleted AFTER INSERT ON account_deletions BEGIN DELETE FROM access_csv_previews WHERE user_id=NEW.user_id; END;''')
    def live():
        if preview:abort(403,description='CSV-Zugangsfreigaben nur in der geschützten Installation, nicht in der öffentlichen Vorschau.')
    def namekey(value):
        text=unicodedata.normalize('NFKC',value).casefold()
        text=re.sub(r'\([^)]*\)',' ',text)
        return ' '.join(x for x in re.findall(r'\w+',text) if x not in ['herr','frau','herrn','dr','prof','und'])
    def units(value):return set(re.findall(r'254/\d{3}',value))
    def parse():
        f=request.files.get('file')
        if not f:abort(400,description='Bitte CSV-Datei auswählen.')
        raw=f.read(1000001)
        if len(raw)>1000000:abort(400,description='CSV höchstens 1 MB.')
        try:
            text=raw.decode('utf-8-sig')
            if not any(ch in text.splitlines()[0] for ch in ';,\t'):reader=csv.DictReader(io.StringIO(text),delimiter=';')
            else:reader=csv.DictReader(io.StringIO(text),dialect=csv.Sniffer().sniff(text[:8192],delimiters=';,\t'))
            data=list(reader)
        except (UnicodeError,csv.Error,IndexError):abort(400,description='Bitte UTF-8-CSV mit Kopfzeile und Semikolon, Komma oder Tab verwenden.')
        if not 1<=len(data)<=300:abort(400,description='Bitte 1–300 Datenzeilen verwenden.')
        aliases={'email':'email','e-mail':'email','e-mail-adresse':'email','emailadresse':'email','label':'label','name':'label','eigentümer':'label','eigentuemer':'label','units':'units','einheiten':'units','owner_id':'owner_id','eigentümer-id':'owner_id','crossed':'crossed','gestrichen':'crossed'}
        rows=[]
        for line,row in enumerate(data,2):
            if None in row:abort(400,description=f'CSV-Zeile {line}: falsche Spaltenanzahl.')
            clean={aliases[k.strip().lower()]:v.strip() if v else '' for k,v in row.items() if k and k.strip().lower() in aliases}
            if 'email' not in clean:abort(400,description='CSV-Kopfzeile braucht email oder E-Mail.')
            if any(len(v)>1000 for v in clean.values()):abort(400,description=f'CSV-Zeile {line}: Feld zu lang.')
            try:address=email_value(clean['email'])
            except ValueError:abort(400,description=f'CSV-Zeile {line}: ungültige E-Mail-Adresse.')
            oid=clean.get('owner_id','')
            if oid and not re.fullmatch(r'[1-9]\d{0,9}',oid):abort(400,description=f'CSV-Zeile {line}: ungültige Eigentümer-ID.')
            rows.append(dict(line=line,email=address,label=clean.get('label',''),units=clean.get('units',''),owner_id=int(oid) if oid else None,crossed=clean.get('crossed','').lower() in ['ja','yes','true','1']))
        return rows
    def fingerprint(c):
        tables=['owners','users','owner_access','management_access','offline_owners','account_deletions','retired_owners']
        data={t:[dict(r) for r in c.execute('SELECT * FROM '+t+' ORDER BY 1')] for t in tables}
        return hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()
    def plan(c,rows):
        owners=[dict(r) for r in c.execute('SELECT * FROM owners WHERE id NOT IN (SELECT owner_id FROM retired_owners)')];users=[dict(r) for r in c.execute('SELECT * FROM users')];groups={};skipped=[]
        def skip(row,reason):skipped.append(dict(line=row['line'],label=row['label'],units=row['units'],reason=reason))
        for r in rows:
            if not r['email']:skip(r,'Keine E-Mail-Adresse');continue
            found=[];unitset=units(r['units'])
            if r['owner_id']:found=[o for o in owners if o['id']==r['owner_id']]
            elif unitset:found=[o for o in owners if units(o['units'])==unitset]
            elif not r['units']:
                ids={o['id'] for o in owners if o['email'].lower()==r['email'].lower()}|{u['owner_id'] for u in users if u['role']=='member' and u['owner_id'] and u['email'].lower()==r['email'].lower()}
                found=[o for o in owners if o['id'] in ids]
            if len(found)!=1:skip(r,'Keine eindeutige vorhandene Eigentümerzuordnung; Einheiten oder Eigentümer-ID ergänzen');continue
            o=found[0]
            if (r['units'] and (not unitset or units(o['units'])!=unitset)) or (r['label'] and namekey(o['label'])!=namekey(r['label'])):skip(r,'Name/Einheiten widersprechen der vorhandenen Partei');continue
            group=groups.setdefault(o['id'],dict(owner=o,rows=[]));group['rows'].append(r)
        eligible=[]
        for oid,g in groups.items():
            o=g['owner'];rs=g['rows'];addresses={r['email'].lower():r['email'] for r in rs};accounts=[u for u in users if u['owner_id']==oid];reason=None
            if c.execute('SELECT owner_id FROM offline_owners WHERE owner_id=?',(oid,)).fetchone():reason='Bestehenden persönlichen Einmalcode-Zugang gesondert prüfen'
            elif any(u['role']!='member' for u in accounts):reason='Partei mit Administrations-/Verwaltungskonto gesondert prüfen'
            elif any(c.execute('SELECT user_id FROM account_deletions WHERE user_id=?',(u['id'],)).fetchone() for u in accounts):reason='Entferntes Konto nicht automatisch wiederherstellen'
            elif len(accounts)>1:reason='Mehrere Konten derselben Partei gesondert prüfen'
            current=accounts[0] if len(accounts)==1 else None
            prior=c.execute('SELECT email FROM owner_access WHERE owner_id=?',(oid,)).fetchone()
            preferred=[current['email']] if current else ([prior['email']] if prior else [])+[o['email']]
            chosen=next((addresses[e.lower()] for e in preferred if e and e.lower() in addresses),None)
            if current and not chosen:reason=reason or 'CSV-Adresse weicht von vorhandener Anmeldung ab; Login wird nicht überschrieben'
            if not chosen and len(addresses)==1:chosen=next(iter(addresses.values()))
            if not chosen:reason=reason or 'Mehrere mögliche E-Mail-Adressen, keine bestehende Hauptadresse eindeutig bestätigt'
            if chosen:
                if any(u['email'].lower()==chosen.lower() and u['owner_id']!=oid for u in users):reason=reason or 'Adresse gehört zu anderem Konto'
                if any(x['id']!=oid and x['email'].lower()==chosen.lower() for x in owners):reason=reason or 'Adresse ist bei anderer Eigentümerpartei hinterlegt'
                if c.execute('SELECT owner_id FROM owner_access WHERE lower(email)=lower(?) AND owner_id!=?',(chosen,oid)).fetchone():reason=reason or 'Adresse ist anderer Zugangsfreigabe zugeordnet'
                if c.execute('SELECT email FROM management_access WHERE lower(email)=lower(?) AND active=1 AND expires>?',(chosen,time.time())).fetchone():reason=reason or 'Adresse für Hausverwaltung vorgesehen'
            if reason:
                for r in rs:skip(r,reason)
                continue
            selected=[r for r in rs if r['email'].lower()==chosen.lower()]
            eligible.append(dict(owner_id=oid,label=o['label'],units=o['units'],email=chosen,old_email=o['email'],account_id=current['id'] if current else None,approved=bool(current and current['approved']),crossed=any(r['crossed'] for r in selected),replacement=bool((o['email'] and o['email'].lower()!=chosen.lower()) or (prior and prior['email'].lower()!=chosen.lower())),alternatives=len(addresses)-1))
        duplicate={x['email'].lower() for x in eligible if sum(y['email'].lower()==x['email'].lower() for y in eligible)>1}
        for x in eligible[:]:
            if x['email'].lower() in duplicate:
                eligible.remove(x)
                for r in groups[x['owner_id']]['rows']:skip(r,'Gleiche Adresse mehreren CSV-Parteien zugeordnet')
        return dict(eligible=eligible,skipped=skipped,total=len(rows),replacements=sum(x['replacement'] for x in eligible),crossed=sum(x['crossed'] for x in eligible))
    @app.post('/api/admin/access/csv/preview')
    @auth(True)
    def preview_csv():
        live();limited('access-csv:'+str(request.user['id']),20,3600);rows=parse();token=secrets.token_urlsafe(32)
        with db() as c:
            c.execute('BEGIN IMMEDIATE');c.execute('DELETE FROM access_csv_previews WHERE expires<?',(time.time(),));result=plan(c,rows);payload=dict(rows=rows,fingerprint=fingerprint(c),result=result)
            c.execute('INSERT INTO access_csv_previews VALUES(?,?,?,?,0)',(token,request.user['id'],cipher.encrypt(json.dumps(payload).encode()).decode(),time.time()+1800))
        return jsonify(token=token,**result)
    @app.post('/api/admin/access/csv/commit')
    @auth(True)
    def commit_csv():
        live();j=request.get_json(silent=True) or {}
        if j.get('identity_checked') is not True or j.get('confirm') is not True:abort(400,description='Identität/Berechtigung und gemeinsame Freigabe bestätigen.')
        with db() as c:
            c.execute('BEGIN IMMEDIATE');draft=c.execute('SELECT * FROM access_csv_previews WHERE token=? AND user_id=?',(str(j.get('token','')),request.user['id'])).fetchone()
            if not draft or draft['used'] or draft['expires']<time.time():abort(409,description='Vorschau abgelaufen oder schon verwendet; CSV erneut prüfen.')
            try:payload=json.loads(cipher.decrypt(draft['payload'].encode()))
            except (InvalidToken,ValueError):abort(409,description='Vorschau nicht mehr lesbar; CSV erneut prüfen.')
            if payload['fingerprint']!=fingerprint(c):abort(409,description='Eigentümer-/Zugangsdaten inzwischen geändert. CSV neu prüfen; nichts wurde freigegeben.')
            result=plan(c,payload['rows'])
            if result!=payload['result']:abort(409,description='Zuordnung seit Vorschau verändert. Bitte CSV erneut prüfen.')
            user=c.execute('SELECT * FROM users WHERE id=?',(request.user['id'],)).fetchone()
            if not user or user['role']!='admin' or not user['approved'] or user['password']!=request.user['password'] or (app.extensions.get('access_check') and not app.extensions['access_check'](c,user)):abort(403)
            items=result['eligible']
            if not items:abort(400,description='Keine eindeutig passenden Parteien zur Freigabe.')
            if result['replacements'] and j.get('replace_existing') is not True:abort(400,description='Abweichende Kontakt-/Zugangsadressen gesondert bestätigen.')
            if result['crossed'] and j.get('include_crossed') is not True:abort(400,description='Gestrichene Quellangaben zusätzlich auf aktuelle Zuständigkeit prüfen und bestätigen.')
            enabled=0;existing=0
            for x in items:
                oid=x['owner_id'];c.execute('UPDATE owners SET email=? WHERE id=?',(x['email'],oid))
                prior=c.execute('SELECT email,active FROM owner_access WHERE owner_id=?',(oid,)).fetchone()
                if not prior or not prior['active'] or prior['email'].lower()!=x['email'].lower():
                    c.execute('DELETE FROM access_sessions WHERE user_id IN (SELECT id FROM users WHERE owner_id=?)',(oid,));c.execute('UPDATE access_otps SET used=1 WHERE owner_id=?',(oid,))
                c.execute('INSERT INTO owner_access VALUES(?,?,1,?,?) ON CONFLICT(owner_id) DO UPDATE SET email=excluded.email,active=1,checked_by=excluded.checked_by,checked_at=excluded.checked_at',(oid,x['email'],request.user['id'],now()))
                if x['account_id']:
                    existing+=1
                    if not x['approved']:c.execute("UPDATE users SET approved=1 WHERE id=? AND role='member'",(x['account_id'],));enabled+=1
                c.execute('INSERT INTO mail_book(label,units,email,owner_id,crossed,published,note,updated) VALUES(?,?,?,?,?,1,?,?) ON CONFLICT(label,email) DO UPDATE SET units=excluded.units,owner_id=excluded.owner_id,crossed=excluded.crossed,published=1,updated=excluded.updated',(x['label'],x['units'],x['email'],oid,int(x['crossed']),'Über geprüfte CSV-Sammelfreigabe übernommen',now()))
            c.execute("UPDATE access_csv_previews SET used=1,payload='' WHERE token=?",(draft['token'],));audit(c,'owner_csv_access_granted',f'{len(items)} vorhandene Parteien zugelassen, {enabled} bestehende Konten aktiviert; keine Kontoanlage/Passwort-/Stimmrechtsänderung, kein Versand')
        return jsonify(ok=True,authorized=len(items),enabled=enabled,already_active=existing-enabled,registration_ready=len(items)-existing,skipped=len(result['skipped']))
