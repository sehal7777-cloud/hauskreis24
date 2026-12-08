"""Dokumentrechte und Inhalts-Dubletten. Keine automatische PDF-Schwärzung."""
import hashlib,json,re
from pathlib import Path
from flask import request,jsonify,abort

def install_document_control(app,db,auth,audit,now,upload_dir):
    with db() as c:
        c.executescript('''
CREATE INDEX IF NOT EXISTS documents_stored_lookup ON documents(stored);
CREATE TABLE IF NOT EXISTS document_fingerprints(sha256 TEXT PRIMARY KEY,document_id INTEGER UNIQUE);
CREATE TABLE IF NOT EXISTS document_removals(stored TEXT PRIMARY KEY,sha256 TEXT NOT NULL,removed TEXT NOT NULL,removed_by INTEGER NOT NULL);
''')
        # Auch vorhandene Dateien und noch nicht registrierte private Originale reservieren.
        for d in c.execute('SELECT id,stored FROM documents WHERE id NOT IN (SELECT document_id FROM document_fingerprints WHERE document_id IS NOT NULL)').fetchall():
            path=upload_dir/d['stored']
            if path.is_file():c.execute('INSERT OR IGNORE INTO document_fingerprints VALUES(?,?)',(hashlib.sha256(path.read_bytes()).hexdigest(),d['id']))
        manifest=upload_dir.parent/'private_documents.json'
        if manifest.exists():
            for d in json.loads(manifest.read_text()):
                if not c.execute('SELECT stored FROM document_removals WHERE stored=?',(d.get('stored'),)).fetchone():
                    c.execute('INSERT OR IGNORE INTO document_fingerprints VALUES(?,NULL)',(d['sha256'],))

    @app.post('/api/documents/<int:did>/delete')
    @auth()
    def delete_document(did):
        with db() as c:
            c.execute('BEGIN IMMEDIATE');d=c.execute('SELECT * FROM documents WHERE id=?',(did,)).fetchone()
            if not d:abort(404)
            if request.user['role']!='admin' and d['user_id']!=request.user['id']:abort(403)
            if (request.get_json(silent=True) or {}).get('confirm') is not True:abort(400,description='Löschung ausdrücklich bestätigen.')
            app.extensions['personal_plan_retire_source'](c,d)
            path=upload_dir/d['stored'];sha=hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else ''
            c.execute('INSERT OR REPLACE INTO document_removals VALUES(?,?,?,?)',(d['stored'],sha,now(),request.user['id']))
            # Abgleich nach Entfernen einer Rechnung nicht fälschlich als bestätigt stehenlassen.
            for r in c.execute('SELECT entry_key FROM evidence_reviews WHERE document_id=?',(did,)).fetchall():
                c.execute("INSERT INTO evidence_history(entry_key,details,created,user_id) VALUES(?,?,?,?)",(r['entry_key'],json.dumps({'action':'document_deleted','document_id':did,'status':'missing'}),now(),request.user['id']))
            c.execute("UPDATE evidence_reviews SET document_id=NULL,invoice_cents=NULL,status='missing',note='Verknüpfte Datei wurde gelöscht; erneute Belegprüfung erforderlich.',updated=?,user_id=? WHERE document_id=?",(now(),request.user['id'],did))
            c.execute('DELETE FROM invoice_checks WHERE document_id=?',(did,));c.execute('DELETE FROM invoice_intake WHERE document_id=?',(did,))
            c.execute('DELETE FROM document_fingerprints WHERE document_id=? OR sha256=?',(did,sha));c.execute('DELETE FROM documents WHERE id=?',(did,))
            audit(c,'document_deleted',f'Dokument {did}; Inhalt entfernt; durch berechtigtes Konto {request.user["id"]}')
        # Tombstone verhindert erneuten automatischen Import aus dem privaten Manifest.
        try:path.unlink(missing_ok=True)
        except OSError:return jsonify(ok=True,message='Datei aus der App entfernt. Physische Bereinigung durch Serveradministration erforderlich.'),200
        return jsonify(ok=True,message='Datei gelöscht. Bereits heruntergeladene Kopien und vorhandene Sicherungen werden dadurch nicht entfernt.')

    @app.post('/api/admin/documents/<int:did>/edit')
    @auth('content')
    def edit_document(did):
        j=request.get_json(silent=True) or {};name=j.get('name','');year=j.get('document_year')
        if not isinstance(name,str) or not 1<=len(name.strip())<=200 or any(x in name for x in ['/', '\\']) or any(ord(x)<32 for x in name):abort(400,description='Bitte gültigen Dateinamen ohne Pfadangaben angeben.')
        try:year=int(year) if year not in [None,''] else None
        except (ValueError,TypeError):abort(400)
        if year is not None and not 1900<=year<=2200:abort(400)
        with db() as c:
            d=c.execute('SELECT * FROM documents WHERE id=?',(did,)).fetchone()
            if not d:abort(404)
            if d['category']=='personal_plan' and not app.extensions['content_document_access'](d,request.user):abort(403)
            app.extensions['personal_plan_edit_guard'](c,d,year)
            if d['category']=='personal_plan' and d['document_year']!=year:app.extensions['personal_plan_retire_source'](c,d)
            if Path(name).suffix.lower()!=Path(d['stored']).suffix.lower():abort(400,description='Dateiendung darf nicht geändert werden.')
            if d['category'] in ['annual','personal_plan'] and year is None:abort(400,description='Persönliche Abrechnung benötigt ein Jahr.')
            c.execute('UPDATE documents SET name=?,document_year=? WHERE id=?',(name.strip(),year,did));audit(c,'document_metadata_edited',f'Dokument {did}; Name/Jahr korrigiert; Originalinhalt unverändert')
        return jsonify(ok=True,message='Name und Jahr korrigiert. Originalinhalt und Freigabe unverändert.')
