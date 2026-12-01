"""Haus -> Wohnungen, sparsame persönliche Finanzwerte. Keine automatische Kostenverteilung."""
import json,re,hashlib
from pathlib import Path
from flask import request,jsonify,abort
from property_module import cents,eur

FINANCIAL_FIELDS={
 'annual_costs_cents':'Abrechnung: Kosten / Lasten',
 'advance_soll_cents':'Reguläres Hausgeld · Soll',
 'advance_ist_cents':'Reguläres Hausgeld · Ist laut Abrechnungskonto',
 'special_credited_cents':'Sonderumlage · in Abrechnung berücksichtigt',
 'statement_due_cents':'Ausgewiesene Abrechnungsnachzahlung',
 'statement_credit_cents':'Ausgewiesenes Abrechnungsguthaben',
 'reported_arrears_cents':'Ausgewiesener Rückstand · Klärung erforderlich',
 'reported_net_credit_cents':'Ausgewiesenes Guthaben nach Verrechnung',
 'heating_included_cents':'Enthaltene Heiz- / Wasserkosten',
 'repairs_included_cents':'Enthaltener Anteil am Reparaturkonto',
}

def install_housing(app,db,auth,audit,now,preview):
    with db() as c:
        if 'parent_id' not in {r[1] for r in c.execute('PRAGMA table_info(property_units)')}:
            c.execute('ALTER TABLE property_units ADD COLUMN parent_id INTEGER REFERENCES property_units(id)')
        if 'unit_number' not in {r[1] for r in c.execute('PRAGMA table_info(property_units)')}:
            c.execute('ALTER TABLE property_units ADD COLUMN unit_number INTEGER')
        c.executescript('''
CREATE INDEX IF NOT EXISTS property_units_parent ON property_units(parent_id);
CREATE TABLE IF NOT EXISTS property_financials(id INTEGER PRIMARY KEY,unit_id INTEGER NOT NULL REFERENCES property_units(id),year INTEGER NOT NULL,values_json TEXT NOT NULL,source_label TEXT NOT NULL DEFAULT '',note TEXT NOT NULL DEFAULT '',updated TEXT NOT NULL,UNIQUE(unit_id,year));
''')
        # Nur explizit neu geordnete Hausakten ergänzen, keine vorhandenen echten oder fiktiven Wohnungsakten umdeuten.
        layout=json.loads((Path(__file__).parent/'freigegebene_daten/hausstruktur.json').read_text())
        allrows=c.execute('SELECT id,house,kind FROM property_units').fetchall()
        if len(allrows)==len(layout) and all(r['kind']=='house' for r in allrows) and {r['house'] for r in allrows}=={h['address'] for h in layout}:
            houses={r['house']:r['id'] for r in allrows}
            for house in layout:
                for unit in house['units']:
                    c.execute("INSERT INTO property_units(code,house,floor,position,kind,parent_id,note,created,unit_number) VALUES(?,?,?,?,'unit',?,?,?,?)",(unit['label'],house['address'],unit['floor'],unit['position'],houses[house['address']],'Struktur aus vorhandener Liste; Eigentümerzuordnung und Einzelbeträge getrennt zu prüfen.',now(),unit.get('unit_number')))

    def promote_documents(c,user):
        # Nur lokales privates Übergabepaket, niemals aus der öffentlichen Vorschau laden.
        # Datenverzeichnis aus dem aktiven SQLite-Verbindungsziel ableiten.
        if preview or user.get('role')!='admin':return
        database=c.execute('PRAGMA database_list').fetchone()[2]
        data_dir=Path(database).parent
        manifest=data_dir/'private_documents.json'
        if not manifest.exists():return
        try:items=json.loads(manifest.read_text())
        except (ValueError,OSError):return
        for d in items:
            stored=d.get('stored','')
            if not re.fullmatch(r'[a-f0-9]{48}\.pdf',stored):continue
            if c.execute('SELECT stored FROM document_removals WHERE stored=?',(stored,)).fetchone():continue
            path=data_dir/'uploads'/stored
            if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=d.get('sha256'):continue
            if c.execute('SELECT id FROM documents WHERE stored=?',(stored,)).fetchone():continue
            unit=c.execute("SELECT id FROM property_units WHERE unit_number=? AND kind='unit'",(d.get('unit_number'),)).fetchone() if d.get('unit_number') else None
            if d.get('unit_number') and not unit:continue
            cur=c.execute('INSERT INTO documents(name,stored,size,audience,recipients,created,user_id,unit_id,document_year,category) VALUES(?,?,?,?,?,?,?,?,?,?)',(d['name'],stored,path.stat().st_size,'unit' if unit else 'selected','[]',now(),user['id'],unit['id'] if unit else None,d.get('year'),d.get('category','report')))
            c.execute('INSERT INTO document_fingerprints VALUES(?,?) ON CONFLICT(sha256) DO UPDATE SET document_id=excluded.document_id',(d['sha256'],cur.lastrowid))
        # Die leere Empfängerliste gibt Altakten nicht automatisch an später angelegte Konten frei.
    app.extensions['promote_private_documents']=promote_documents

    def state(c,prop,user=None):
        if user and user['role']=='management':return {'financials':[]}
        ids=[u['id'] for u in prop['units'] if u['kind']!='house']
        if not ids:return {'financials':[]}
        data=[]
        for row in c.execute('SELECT * FROM property_financials WHERE unit_id IN ('+','.join('?' for _ in ids)+') ORDER BY year DESC',ids):
            r=dict(row);r['values']=json.loads(r.pop('values_json'));data.append(r)
        return {'financials':data}

    @app.post('/api/property/financials')
    @auth(True)
    def save_financials():
        if preview:abort(403,description='Persönliche Finanzwerte nur im geschützten Betrieb hinterlegen.')
        j=request.get_json(silent=True) or {}
        try:
            uid=int(j.get('unit_id'));year=int(j.get('year'))
            if not 1900<=year<=2200:raise ValueError()
        except (TypeError,ValueError):abort(400,description='Wohnung und Jahr angeben.')
        data=j.get('values')
        if not isinstance(data,dict) or any(k not in FINANCIAL_FIELDS for k in data):abort(400,description='Ungültige Finanzfelder.')
        clean={}
        for key in FINANCIAL_FIELDS:
            v=data.get(key)
            if v is None or v=='':clean[key]=None
            elif isinstance(v,bool) or not isinstance(v,str):abort(400,description='Beträge als Euro-Eingabe mit maximal 2 Nachkommastellen angeben.')
            else:clean[key]=cents(v,True)
        source=j.get('source_label','');note=j.get('note','')
        if not isinstance(source,str) or not source.strip() or len(source)>300 or not isinstance(note,str) or len(note)>5000:abort(400,description='Quelle und Hinweise prüfen.')
        with db() as c:
            unit=c.execute('SELECT kind FROM property_units WHERE id=?',(uid,)).fetchone()
            if not unit:abort(404)
            if unit['kind']=='house':abort(400,description='Bitte eine einzelne Wohnung wählen.')
            c.execute('INSERT INTO property_financials(unit_id,year,values_json,source_label,note,updated) VALUES(?,?,?,?,?,?) ON CONFLICT(unit_id,year) DO UPDATE SET values_json=excluded.values_json,source_label=excluded.source_label,note=excluded.note,updated=excluded.updated',(uid,year,json.dumps(clean),source.strip(),note,now()))
            if app.extensions.get('sync_comparison_financials'):app.extensions['sync_comparison_financials'](c,uid,year,clean,source.strip(),note)
            audit(c,'unit_financials_saved',f'Wohnung {uid}, Jahr {year}; dokumentierte Kontowerte')
        return jsonify(ok=True)

    def report_blocks(c,uid,year):
        result=[]
        for row in c.execute('SELECT * FROM property_financials WHERE unit_id=? ORDER BY year DESC',(uid,)):
            if year is not None and row['year']!=year:continue
            v=json.loads(row['values_json'])
            result.append((f'Kosten und Kontowerte {row["year"]}', '\n'.join(label+': '+eur(v.get(key)) for key,label in FINANCIAL_FIELDS.items())+'\nQuelle: '+row['source_label']+'\n'+row['note']+'\nFehlende Werte sind nicht erfasst, nicht 0 EUR. Kontowerte sind kein unabhängiger Bankzahlungsnachweis. Enthaltene Heiz- und Reparaturkosten nicht erneut addieren.'))
        return result
    return state,report_blocks
