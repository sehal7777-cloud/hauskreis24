"""Nicht destruktive Strukturvervollstaendigung; rein temporaere Testdaten."""
import json,sqlite3,unittest
from pathlib import Path
from housing_module import ensure_source_hierarchy
LAYOUT=json.loads((Path(__file__).parent/'freigegebene_daten/hausstruktur.json').read_text())
STAMP=lambda:'2026-01-01T00:00:00+00:00'

class HierarchyRepairTest(unittest.TestCase):
    def setUp(self):
        self.c=sqlite3.connect(':memory:');self.c.row_factory=sqlite3.Row;self.c.execute('PRAGMA foreign_keys=ON')
        self.c.executescript('''CREATE TABLE property_units(id INTEGER PRIMARY KEY,code TEXT UNIQUE NOT NULL,house TEXT NOT NULL,kind TEXT NOT NULL DEFAULT 'unit',floor TEXT NOT NULL DEFAULT '',position TEXT NOT NULL DEFAULT '',area TEXT NOT NULL DEFAULT '',owner_id INTEGER,note TEXT NOT NULL DEFAULT '',created TEXT NOT NULL,parent_id INTEGER REFERENCES property_units(id),unit_number INTEGER);
CREATE TABLE documents(id INTEGER PRIMARY KEY,unit_id INTEGER REFERENCES property_units(id),stored TEXT);
CREATE TABLE property_financials(unit_id INTEGER REFERENCES property_units(id),year INTEGER,values_json TEXT);
''')
    def tearDown(self):self.c.close()
    def house(self,uid,address):self.c.execute("INSERT INTO property_units(id,code,house,kind,created) VALUES(?,?,?,'house',?)",(uid,address,address,STAMP()))
    def unit(self,uid,number,address,parent=None,code=None):self.c.execute("INSERT INTO property_units(id,code,house,parent_id,unit_number,created) VALUES(?,?,?,?,?,?)",(uid,code or 'Wohnung '+str(number),address,parent,number,STAMP()))
    def snapshot(self):return [tuple(r) for r in self.c.execute('SELECT * FROM property_units ORDER BY id')]
    def repair(self):return ensure_source_hierarchy(self.c,LAYOUT,STAMP)
    def test_01_empty_creates_only_structure(self):
        s=self.repair();self.assertEqual((s['status'],s['houses'],s['units'],s['added']),('ready',9,72,81))
        self.assertEqual(self.c.execute('SELECT count(*) FROM property_units WHERE owner_id IS NOT NULL').fetchone()[0],0)
        self.assertEqual(self.c.execute('SELECT count(*) FROM property_financials').fetchone()[0],0)
    def test_02_idempotent(self):
        self.repair();before=self.snapshot();s=self.repair();self.assertEqual(s['added'],0);self.assertEqual(s['linked'],0);self.assertEqual(self.snapshot(),before)
    def test_03_existing_nine_houses_completed(self):
        for n,h in enumerate(LAYOUT,101):self.house(n,h['address'])
        s=self.repair();self.assertEqual(s['added'],72)
        for n,h in enumerate(LAYOUT,101):self.assertEqual(self.c.execute('SELECT house FROM property_units WHERE id=?',(n,)).fetchone()[0],h['address'])
    def test_04_existing_references_and_private_fields_preserved(self):
        self.house(100,'Friedrichstraße 22');self.unit(200,16,'Friedrichstraße 22')
        self.c.execute("UPDATE property_units SET floor='Manuell gepflegt',owner_id=7,area='70.58',note='Privater Testhinweis',unit_number=NULL WHERE id=200")
        self.c.execute("INSERT INTO documents VALUES(1,200,'synthetic-protected.pdf')");self.c.execute("INSERT INTO property_financials VALUES(200,2025,'{\"annual_costs_cents\":12345}')")
        s=self.repair();self.assertEqual(s['status'],'ready');r=self.c.execute('SELECT * FROM property_units WHERE id=200').fetchone()
        self.assertEqual((r['parent_id'],r['unit_number'],r['owner_id'],r['area'],r['floor'],r['note']),(100,16,7,'70.58','Manuell gepflegt','Privater Testhinweis'))
        self.assertEqual(tuple(self.c.execute('SELECT * FROM documents').fetchone()),(1,200,'synthetic-protected.pdf'))
        self.assertEqual(self.c.execute('SELECT values_json FROM property_financials').fetchone()[0],'{"annual_costs_cents":12345}')
    def test_05_flat_verified_units_get_houses_without_new_unit_ids(self):
        for h in LAYOUT:
            for u in h['units']:self.unit(u['unit_number'],u['unit_number'],h['address'])
        s=self.repair();self.assertEqual((s['added'],s['linked']),(9,72))
        self.assertEqual({r[0] for r in self.c.execute("SELECT id FROM property_units WHERE kind='unit'")},set(range(1,73)))
    def test_06_unknown_or_contradictory_data_blocks_all_changes(self):
        self.unit(1,16,'Unbekannte Anschrift');before=self.snapshot();s=self.repair();self.assertEqual(s['status'],'needs_review');self.assertEqual(before,self.snapshot())
    def test_07_wrong_parent_is_not_reassigned(self):
        self.house(100,'Friedrichstraße 20');self.unit(200,16,'Friedrichstraße 22',100);before=self.snapshot();self.assertEqual(self.repair()['status'],'needs_review');self.assertEqual(before,self.snapshot())
    def test_08_source_mapping_16_is_third_floor_right(self):
        self.repair();r=self.c.execute("SELECT u.house,u.floor,u.position,p.house AS parent FROM property_units u JOIN property_units p ON p.id=u.parent_id WHERE u.unit_number=16").fetchone()
        self.assertEqual((r['house'],r['parent'],r['floor'],r['position']),('Friedrichstraße 22','Friedrichstraße 22','3. Obergeschoss','rechts'))

    def test_09_complete_structure_reads_without_write_transaction(self):
        self.repair();self.c.commit();statements=[];self.c.set_trace_callback(statements.append)
        self.assertEqual(self.repair()['added'],0);self.assertFalse(self.c.in_transaction)
        self.assertFalse(any(s.upper().startswith(('BEGIN','UPDATE','INSERT','DELETE')) for s in statements))
    def test_10_missing_structure_rechecked_under_write_lock(self):
        statements=[];self.c.set_trace_callback(statements.append)
        self.assertEqual(self.repair()['added'],81)
        self.assertEqual(sum(s.upper().startswith('BEGIN IMMEDIATE') for s in statements),1)
        self.assertGreaterEqual(sum(s.startswith('SELECT * FROM property_units') for s in statements),2)

if __name__=='__main__':unittest.main(verbosity=2)
