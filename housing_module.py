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

def ensure_source_hierarchy(c,layout,now):
    """Nur belegte leere/kanonische Teilstruktur ergaenzen. IDs und Nutzdaten bleiben.
    Unbekannte oder widerspruechliche Akten sperren jede automatische Aenderung.
    Admin-Strukturpruefung ohne Schreibsperre, solange keine Ergaenzung noetig ist.
    """
    rows=[dict(r) for r in c.execute('SELECT * FROM property_units')]
    addresses={h['address']:h for h in layout}
    expected={u['unit_number']:(h['address'],u) for h in layout for u in h['units']}
    houses={};units={};byid={r['id']:r for r in rows};codes={r['code'] for r in rows}
    def blocked(reason):return {'status':'needs_review','reason':reason,'houses':sum(r['kind']=='house' for r in rows),'units':sum(r['kind']=='unit' for r in rows),'added':0}
    if len(addresses)!=9 or set(expected)!=set(range(1,73)):return blocked('Mitgelieferte Hausstruktur ist unvollstaendig.')
    for r in rows:
        if r['kind']=='house':
            if r['house'] not in addresses or r['house'] in houses or r['parent_id'] is not None:return blocked('Unbekannte oder doppelte Hausakte; keine automatische Umdeutung.')
            houses[r['house']]=r
        elif r['kind']=='unit':
            match=re.fullmatch(r'(?:Wohnung\s+|254/)(\d{1,3})',r['code'])
            fromcode=int(match[1]) if match else None
            number=r['unit_number'] if r['unit_number'] is not None else fromcode
            if number not in expected or number in units or (fromcode is not None and fromcode!=number):return blocked('Wohnungsnummer fehlt, ist doppelt oder widerspruechlich; Zuordnung zuerst pruefen.')
            address,definition=expected[number]
            if r['house']!=address:return blocked('Wohnungsnummer und Gebaeude widersprechen der vorhandenen Liste; nichts automatisch veraendert.')
            if r['parent_id'] is not None:
                parent=byid.get(r['parent_id'])
                if not parent or parent['kind']!='house' or parent['house']!=address:return blocked('Vorhandene Elternakte passt nicht zur Wohnung; keine automatische Umhaengung.')
            units[number]=r
        else:return blocked('Unbekannter Akten-Typ; bestehende Daten bleiben unangetastet.')
    # Alle Kollisionen vor der ersten Aenderung pruefen.
    for address in addresses:
        if address not in houses and address in codes:return blocked('Gebaeudebezeichnung ist bereits als andere Akte vergeben.')
    for number,(address,definition) in expected.items():
        if number not in units and definition['label'] in codes:return blocked('Wohnungsbezeichnung ist bereits anderweitig vergeben.')
    needs_write=len(houses)!=9 or len(units)!=72 or any(r['parent_id'] is None or r['unit_number'] is None for r in units.values())
    if needs_write and not c.in_transaction:
        c.execute('BEGIN IMMEDIATE')
        # Recheck after obtaining the lock: another request may have completed it.
        return ensure_source_hierarchy(c,layout,now)
    added=0;linked=0
    for address in addresses:
        if address not in houses:
            cur=c.execute("INSERT INTO property_units(code,house,kind,note,created) VALUES(?,?,'house',?,?)",(address,address,'Gebaeude aus vorhandener Hausstruktur; keine Eigentums- oder Kostenzuordnung.',now()))
            houses[address]={'id':cur.lastrowid};added+=1
    for number,(address,definition) in expected.items():
        if number not in units:
            c.execute("INSERT INTO property_units(code,house,floor,position,kind,parent_id,note,created,unit_number) VALUES(?,?,?,?,'unit',?,?,?,?)",(definition['label'],address,definition['floor'],definition['position'],houses[address]['id'],'Struktur aus vorhandener Liste; Eigentumszuordnung und Einzelbetraege getrennt pruefen.',now(),number));added+=1
        else:
            row=units[number]
            if row['parent_id'] is None or row['unit_number'] is None:
                c.execute('UPDATE property_units SET parent_id=COALESCE(parent_id,?),unit_number=COALESCE(unit_number,?) WHERE id=?',(houses[address]['id'],number,row['id']));linked+=1
    return {'status':'ready','houses':9,'units':72,'added':added,'linked':linked,'reason':'Nur Struktur; keine neuen Eigentuemer, Betraege, Konten oder Freigaben.'}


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

    def ensure_layout(c,user):
        if preview or user['role']!='admin':return None
        status=ensure_source_hierarchy(c,layout,now)
        if status.get('added') or status.get('linked'):audit(c,'housing_structure_completed',f"9 Haeuser; 72 Wohnungen; {status.get('added',0)} neue Strukturakten; {status.get('linked',0)} fehlende Strukturverknuepfungen ergaenzt. Nutzdaten unveraendert.")
        return status
    app.extensions['ensure_housing_layout']=ensure_layout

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
            # Existing records need no re-import: never rehash every original on each /state.
            if c.execute('SELECT id FROM documents WHERE stored=?',(stored,)).fetchone():continue
            path=data_dir/'uploads'/stored
            if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=d.get('sha256'):continue
            unit=c.execute("SELECT id FROM property_units WHERE unit_number=? AND kind='unit'",(d.get('unit_number'),)).fetchone() if d.get('unit_number') else None
            if d.get('unit_number') and not unit:continue
            cur=c.execute('INSERT INTO documents(name,stored,size,audience,recipients,created,user_id,unit_id,document_year,category) VALUES(?,?,?,?,?,?,?,?,?,?)',(d['name'],stored,path.stat().st_size,'unit' if unit else 'selected','[]',now(),user['id'],unit['id'] if unit else None,d.get('year'),d.get('category','report')))
            c.execute('INSERT INTO document_fingerprints VALUES(?,?) ON CONFLICT(sha256) DO UPDATE SET document_id=excluded.document_id',(d['sha256'],cur.lastrowid))
        # Die leere Empfängerliste gibt Altakten nicht automatisch an später angelegte Konten frei.
    app.extensions['promote_private_documents']=promote_documents

    def state(c,prop,user=None):
        if user and user['role']=='management':return {'financials':[]}
        ids=[u['id'] for u in prop['units'] if u['kind']!='house' and (not user or user['role'] in ['admin','member'])]
        if not ids:return {'financials':[]}
        data=[]
        for row in c.execute('SELECT * FROM property_financials WHERE unit_id IN ('+','.join('?' for _ in ids)+') ORDER BY year DESC',ids):
            r=dict(row);r['values']=json.loads(r.pop('values_json'));data.append(r)
        return {'financials':data}

    @app.post('/api/property/financials')
    @auth('content')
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
