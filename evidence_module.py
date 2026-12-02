"""Gemeinsames, bereinigtes Prüfbuch. Kein automatischer Betrugsvorwurf."""
import json,hashlib
from pathlib import Path
from flask import request,jsonify,abort
from property_module import cents


def install_evidence(app,db,auth,audit,now,data_dir,document_access):
    with db() as c:c.executescript('''
CREATE TABLE IF NOT EXISTS evidence_reviews(entry_key TEXT PRIMARY KEY,document_id INTEGER REFERENCES documents(id),invoice_cents INTEGER,status TEXT NOT NULL,note TEXT NOT NULL,updated TEXT NOT NULL,user_id INTEGER NOT NULL REFERENCES users(id));
CREATE TABLE IF NOT EXISTS evidence_history(id INTEGER PRIMARY KEY,entry_key TEXT NOT NULL,details TEXT NOT NULL,created TEXT NOT NULL,user_id INTEGER NOT NULL REFERENCES users(id));
''')
    def load():
        p=data_dir/'maintenance_archive.json'
        if not p.exists():p=Path(__file__).parent/'freigegebene_daten'/'massnahmen_gesamt.json'
        return json.loads(p.read_text()) if p.exists() else {'entries':[],'note':'Noch keine bereinigten Quellbuchungen hinterlegt.'}
    def state(c,user):
        data=load();reviews={r['entry_key']:dict(r) for r in c.execute('SELECT * FROM evidence_reviews')}
        docs={r['id']:dict(r) for r in c.execute('SELECT * FROM documents')}
        for e in data['entries']:
            r=reviews.get(e['key']);d=docs.get(r['document_id']) if r else None
            if r and d and not document_access(d,user):r=None;d=None
            e['review']=r;e['document']={k:d[k] for k in ['id','name','category','document_year']} if d else None
            e['comparison_note']='Originalrechnung fehlt. Kontoliste allein reicht für einen Rechnungsabgleich nicht aus.' if not d else 'Beleg verknüpft; Ausführung und Bankzahlung nicht dadurch nachgewiesen.'
            if r and r['invoice_cents'] is not None:e['comparison_note']+=' Erfasster Rechnungsbetrag stimmt mit der Kontobuchung überein.' if r['invoice_cents']==e['cents'] else 'Betragsabweichung prüfen: Teilbuchung, Umlage, Gutschrift oder Erfassungsfehler möglich; kein Betrugsnachweis.'
        return data
    app.extensions['evidence_state']=state

    @app.get('/api/evidence')
    @auth()
    def evidence():
        with db() as c:return jsonify(state(c,request.user))

    @app.post('/api/evidence/<key>/review')
    @auth('content')
    def evidence_review(key):
        j=request.get_json(silent=True) or {};entry=next((e for e in load()['entries'] if e['key']==key),None)
        if not entry:abort(404)
        status=j.get('status');note=j.get('note','');did=j.get('document_id');amount=cents(j.get('invoice_total'))
        if status not in ['missing','attached','clarify','reviewed'] or not isinstance(note,str) or len(note)>5000 or (did is not None and type(did)!=int):abort(400,description='Status, Beleg und Hinweis prüfen.')
        if status=='reviewed' and (j.get('human_checked') is not True or not did or len(note.strip())<10):abort(400,description='Abgleich mit Originalbeleg manuell bestätigen und dokumentieren.')
        with db() as c:
            if did:
                d=c.execute('SELECT * FROM documents WHERE id=?',(did,)).fetchone()
                if not d or d['audience']!='all' or d['unit_id'] is not None or d['category']!='invoice' or not document_access(d,request.user):abort(400,description='Nur gemeinsam freigegebene Originalrechnungen aus dem Gemeinschaftsbereich verknüpfen. Persönliche Abrechnungen sind keine Rechnung.')
            elif status in ['attached','reviewed'] or amount is not None:abort(400,description='Bitte zuerst eine Originalrechnung hinterlegen und auswählen.')
            payload={'document_id':did,'invoice_cents':amount,'status':status,'note':note.strip()}
            c.execute('INSERT INTO evidence_reviews VALUES(?,?,?,?,?,?,?) ON CONFLICT(entry_key) DO UPDATE SET document_id=excluded.document_id,invoice_cents=excluded.invoice_cents,status=excluded.status,note=excluded.note,updated=excluded.updated,user_id=excluded.user_id',(key,did,amount,status,note.strip(),now(),request.user['id']))
            c.execute('INSERT INTO evidence_history(entry_key,details,created,user_id) VALUES(?,?,?,?)',(key,json.dumps(payload,ensure_ascii=False),now(),request.user['id']));audit(c,'evidence_review_saved',key+'; '+status)
        return jsonify(ok=True)

    @app.get('/api/evidence/<key>/history')
    @auth()
    def evidence_history(key):
        with db() as c:return jsonify(entries=[dict(r) for r in c.execute('SELECT entry_key,details,created FROM evidence_history WHERE entry_key=? ORDER BY id DESC',(key,))])
