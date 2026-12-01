"""Einmalige, ausdrückliche Rücksetzung der fiktiven Objektakten; Gesamtdaten bleiben erhalten."""
import sqlite3
from pathlib import Path
from datetime import datetime,timezone
ADDRESSES=[f'Dresdener Straße {n}' for n in range(2,13,2)]+[f'Friedrichstraße {n}' for n in range(20,25,2)]
def reset(path):
    with sqlite3.connect(path) as c:
        c.execute('PRAGMA foreign_keys=ON')
        # Nur die bekannte fiktive Ausgangsdatenmenge zurücksetzen, nie fremde Akten.
        units=c.execute('SELECT id,note FROM property_units').fetchall()
        if len(units)!=9 or not all(('Beispielwohnung' in note or 'HAUSAKTE:' in note) for _,note in units):
            raise RuntimeError('Unbekannte Akten gefunden: keine automatische Löschung.')
        if any(not name.startswith('DEMO-Einzelabrechnung-') for name, in c.execute('SELECT name FROM documents WHERE unit_id IS NOT NULL OR record_id IS NOT NULL')):
            raise RuntimeError('Andere zugeordnete Dokumente gefunden: Abbruch.')
        c.execute('DELETE FROM documents WHERE unit_id IS NOT NULL OR record_id IS NOT NULL')
        c.execute('DELETE FROM property_allocations');c.execute('DELETE FROM property_statements');c.execute('DELETE FROM property_records');c.execute('DELETE FROM property_units')
        stamp=datetime.now(timezone.utc).isoformat()
        for i,address in enumerate(ADDRESSES,1):
            c.execute('INSERT INTO property_units(id,code,house,note,created,kind) VALUES(?,?,?,?,?,?)',(i,address,address,'HAUSAKTE: Gebäudeadresse, keine einzelne Wohnung. Keine Eigentümer-, Flächen- oder Kostenzuordnung übernommen.',stamp,'house'))
        c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('buildings','9')")
        c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('address','Dresdener Straße 2–12 (gerade) / Friedrichstraße 20–24 (gerade)')")
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--confirm-reset-fictional',action='store_true');args=p.parse_args()
    if not args.confirm_reset_fictional:p.error('Explizite Bestätigung erforderlich.')
    reset(Path(__file__).parent/'data/hauskreis.sqlite');print('\n'.join(ADDRESSES))
