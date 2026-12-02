"""Common structural navigation, private unit data remains owner-bound. Synthetic only."""
import unittest,json,io
import test_secure_access as secure
from test_support import synthetic_pdf

def setup_structure(f):
    with secure.db() as c:
        for table in ['property_records','property_allocations','property_statements','property_financials','property_comparison_values','property_units']:c.execute('DELETE FROM '+table)
        with secure.app.test_request_context(base_url='https://localhost'):secure.app.extensions['ensure_housing_layout'](c,{'role':'admin'})
        ids={r['unit_number']:r['id'] for r in c.execute("SELECT id,unit_number FROM property_units WHERE kind='unit'")}
        for number,owner in [(16,1),(17,2)]:
            uid=ids[number]
            c.execute('UPDATE property_units SET owner_id=?,note=? WHERE id=?',(owner,'PRIVATE-NOTE-'+str(number),uid))
            c.execute('INSERT INTO property_financials(unit_id,year,values_json,source_label,note,updated) VALUES(?,2025,?,?,?,?)',(uid,json.dumps({'annual_costs_cents':number*10000}),'PRIVATE-SOURCE-'+str(number),'PRIVATE-FINANCE-'+str(number),secure.now()))
            c.execute("INSERT INTO property_statements(unit_id,year,costs_cents,advances_cents,status,note,updated,user_id) VALUES(?,2025,123456,100000,'checked',?,?,1)",(uid,'PRIVATE-STATEMENT-'+str(number),secure.now()))
            c.execute("INSERT INTO property_records(unit_id,title,category,status,record_date,created,updated,user_id) VALUES(?,?,'repair','planned','2025-01-01',?,?,1)",(uid,'PRIVATE-RECORD-'+str(number),secure.now(),secure.now()))
            c.execute("INSERT INTO property_comparison_values(year,scope,entity_id,kind,metric,value_cents,coverage_confirmed,source_label,note,updated) VALUES(2027,'unit',?,'plan','plan_total',123456,1,?,?,?)",(uid,'PRIVATE-COMPARE-'+str(number),'PRIVATE-COMPARE-NOTE-'+str(number),secure.now()))
    return ids

class OwnerStructureTest(unittest.TestCase):
    def setUp(self):
        with secure.db() as c:
            for table in ['property_allocations','property_records','property_statements']:c.execute('DELETE FROM '+table)
        self.f=secure.SecureAccessTest();self.f.setUp();self.addCleanup(self.f.doCleanups);self.ids=setup_structure(self.f)
    def state(self):return self.f.get('/api/state').json
    def test_01_member_same_structure_as_admin(self):
        self.f.login();admin=self.state()['property']['units'];self.f.post('/api/logout',{});self.f.csrf=self.f.get('/api/session').json['csrf'];self.f.login('member@example.test');units=self.state()['property']['units']
        keys=('id','code','house','kind','floor','position','parent_id','unit_number')
        self.assertEqual([{k:u[k] for k in keys} for u in units],[{k:u[k] for k in keys} for u in admin]);self.assertEqual(len(units),81)
        self.assertEqual(sum(u['kind']=='house' for u in units),9)
    def test_02_no_assignment_has_structure_and_actuals_not_plans(self):
        with secure.db() as c:c.execute('UPDATE property_units SET owner_id=NULL')
        self.f.login('member@example.test');s=self.state();self.assertEqual(len(s['property']['units']),81);self.assertTrue(all(not u['structure_only'] for u in s['property']['units']))
        self.assertTrue(s['property']['financials']);self.assertTrue(s['property']['statements'])
        self.assertNotIn('PRIVATE-COMPARE-',json.dumps(s))
    def test_03_actuals_shared_and_personal_plan_values_redacted(self):
        self.f.login('member@example.test');s=self.state();text=json.dumps(s)
        self.assertIn('PRIVATE-FINANCE-16',text)
        for marker in ['PRIVATE-NOTE-17','PRIVATE-FINANCE-17','PRIVATE-SOURCE-17','PRIVATE-STATEMENT-17','PRIVATE-RECORD-17']:self.assertIn(marker,text)
        self.assertNotIn('PRIVATE-COMPARE-17',text)
        foreign=next(u for u in s['property']['units'] if u['id']==self.ids[17]);self.assertEqual(foreign['owner_id'],2);self.assertEqual(foreign['owner_label'],'Testpartei 2');self.assertFalse(foreign['structure_only'])
        self.assertEqual({r['unit_id'] for r in s['property']['financials']},{self.ids[16],self.ids[17]})
    def test_04_direct_private_endpoints_still_denied(self):
        self.f.login('member@example.test');uid=self.ids[17]
        self.assertEqual(self.f.get(f'/api/property/units/{uid}/report').status_code,200)
        for path in [f'/api/personal-plans/{uid}/history']:self.assertEqual(self.f.get(path).status_code,403,path)
        r=self.f.c.post('/api/personal-plans/preview',data={'unit_id':str(uid),'year':'2027','file':(io.BytesIO(synthetic_pdf()),'test.pdf')},headers={'X-CSRF-Token':self.f.csrf},base_url='https://localhost');self.assertEqual(r.status_code,403)
        self.assertEqual(self.f.get(f'/api/property/units/{self.ids[16]}/report').status_code,200)
    def test_05_private_document_stays_hidden_even_if_recipient_forged(self):
        with secure.db() as c:c.execute("INSERT INTO documents(id,name,stored,size,audience,recipients,created,user_id,unit_id,category) VALUES(900,'PRIVATE-DOCUMENT-17.pdf','synthetic-missing.pdf',12,'unit','[3]',?,1,?,'personal_plan')",(secure.now(),self.ids[17]))
        self.f.login('member@example.test');self.assertNotIn('PRIVATE-DOCUMENT-17',json.dumps(self.state()))
        for action in ['download','view']:self.assertEqual(self.f.get('/api/documents/900/'+action).status_code,403)
    def test_06_guest_and_management_no_new_access(self):
        self.assertEqual(self.f.get('/api/state').status_code,401);self.f.login('management@example.test');s=self.state();self.assertFalse(s['property']['units']);self.assertFalse(s['property']['financials']);self.assertFalse(s['owners']);self.assertEqual(self.f.get('/api/property/units/'+str(self.ids[17])+'/report').status_code,403)
    def test_07_reading_structure_does_not_change_ownership(self):
        with secure.db() as c:before=[tuple(r) for r in c.execute('SELECT id,owner_id FROM property_units ORDER BY id')]
        self.f.login('member@example.test');self.state();self.state()
        with secure.db() as c:self.assertEqual(before,[tuple(r) for r in c.execute('SELECT id,owner_id FROM property_units ORDER BY id')])

if __name__=='__main__':unittest.main(verbosity=2)
