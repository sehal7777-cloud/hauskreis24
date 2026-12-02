"""Jahre, Pläne, Summenabdeckung und Rechte; nur temporäre Testdaten, kein Versand."""
import os,tempfile,unittest,json
from pathlib import Path
TEMP=tempfile.TemporaryDirectory();os.environ.update(DATA_DIR=TEMP.name,APP_PREVIEW='0',SECRET_KEY='comparison-tests-only-no-real-service-0123456789abcdef')
fixture={'unit_count':4,'annual':{'year':2025,'statement_total_cents':100000,'costs_cents':90000,'heat_water_cents':30000},'repairs':{'total_cents':10000},'plan':{'year':2027,'total_cents':150000,'expenses_cents':130000,'reserve_contribution_cents':20000}}
Path(TEMP.name,'weg_general.json').write_text(json.dumps(fixture))
from app import app,db,now
from test_support import isolate_legacy_auth
isolate_legacy_auth(app)
from werkzeug.security import generate_password_hash

class ComparisonTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with db() as c:
            for i in [1,2]:c.execute('INSERT INTO owners(id,label,address,house,units,verified) VALUES(?,?,?,?,?,0)',(i,'Testpartei '+str(i),'Test','Testhaus',str(i)))
            for i,role,oid in [(1,'admin',None),(2,'member',1)]:c.execute('INSERT INTO users(id,name,email,address,password,role,approved,owner_id,created) VALUES(?,?,?,?,?,?,1,?,?)',(i,'Test',role+'@example.test','Test',generate_password_hash('Testpassword123'),role,oid,now()))
            for i in [100,200]:c.execute("INSERT INTO property_units(id,code,house,kind,created) VALUES(?,?,?,'house',?)",(i,'Testhaus '+str(i),'Testhaus '+str(i),now()))
            for i in range(1,5):c.execute("INSERT INTO property_units(id,code,house,kind,parent_id,owner_id,unit_number,created) VALUES(?,?,?,'unit',?,?,?,?)",(i,'Wohnung '+str(i),'Testhaus '+str(100 if i<3 else 200),100 if i<3 else 200,1 if i==1 else 2,i,now()))
    def setUp(self):
        with db() as c:
            c.execute('DELETE FROM limits');c.execute('DELETE FROM property_financials');c.execute('DELETE FROM property_comparison_values');c.execute('DELETE FROM property_years')
            c.execute('INSERT INTO property_financials(unit_id,year,values_json,source_label,note,updated) VALUES(1,2025,?,?,?,?)',(json.dumps({'annual_costs_cents':12500,'advance_ist_cents':None}),'Fiktive Einzelabrechnung','Test',now()))
        self.c=app.test_client();self.csrf=self.c.get('/api/session',base_url='https://localhost').json['csrf'];self.login('admin')
    def post(self,path,j):return self.c.post(path,json=j,headers={'X-CSRF-Token':self.csrf},base_url='https://localhost')
    def get(self,path):return self.c.get(path,base_url='https://localhost')
    def login(self,role):
        self.post('/api/login',{'email':role+'@example.test','password':'Testpassword123'});self.csrf=self.get('/api/session').json['csrf']
    def save(self,**kw):
        j={'year':2024,'scope':'weg','entity_id':0,'kind':'actual','metric':'annual_costs','value':'100.00','source_label':'Fiktiver Nachweis','coverage_confirmed':True};j.update(kw);return self.post('/api/comparison/values',j)
    def test_01_actual_plan_separate(self):
        r=self.get('/api/comparison?view=years').json;self.assertEqual(next(x for x in r['rows'] if x['year']==2025)['value_cents'],100000);self.assertIsNone(next(x for x in r['rows'] if x['year']==2027)['value_cents'])
        r=self.get('/api/comparison?view=years&kind=plan&metric=plan_total').json;self.assertEqual(next(x for x in r['rows'] if x['year']==2027)['value_cents'],150000)
        self.assertEqual(self.get('/api/comparison?kind=plan&metric=annual_costs').status_code,400)
    def test_02_partial_is_not_building_total(self):
        r=self.get('/api/comparison?view=buildings&year=2025').json;one=next(x for x in r['rows'] if x['id']==100);self.assertEqual((one['covered_units'],one['expected_units']),(1,2));self.assertIsNone(one['value_cents']);self.assertEqual(one['known_subtotal_cents'],12500)
        two=next(x for x in r['rows'] if x['id']==200);self.assertIsNone(two['known_subtotal_cents'])
    def test_03_complete_rollup_and_no_double_count(self):
        self.assertEqual(self.save(scope='unit',entity_id=2,year=2025,value='200.00').status_code,200)
        r=self.get('/api/comparison?view=buildings&year=2025').json;one=next(x for x in r['rows'] if x['id']==100);self.assertEqual(one['value_cents'],32500)
        # Direkter dokumentierter Bereichswert ersetzt Einzelwertsumme, wird nicht hinzugerechnet.
        self.save(scope='building',entity_id=100,year=2025,value='400.00')
        r=self.get('/api/comparison?view=buildings&year=2025').json;self.assertEqual(next(x for x in r['rows'] if x['id']==100)['value_cents'],40000)
    def test_04_member_sees_and_edits_actual_units(self):
        self.login('member');r=self.get('/api/comparison?view=units&year=2025').json;self.assertEqual([x['id'] for x in r['rows']],[1,2,3,4]);self.assertEqual(self.get('/api/comparison?scope=unit&entity_id=2').status_code,200)
        r=self.get('/api/comparison?view=buildings&year=2025').json;self.assertEqual(r['rows'][0]['covered_units'],1);self.assertIsNone(r['rows'][0]['value_cents'])
        self.assertEqual(self.save().status_code,200);self.assertEqual(self.post('/api/property/years',{'year':2031}).status_code,200)
    def test_05_year_registry_old_future_empty(self):
        for y in [2019,2031]:self.assertEqual(self.post('/api/property/years',{'year':y}).status_code,200)
        years=self.get('/api/state').json['comparison']['years'];self.assertIn(2031,[y['year'] for y in years]);self.assertIn(2019,[y['year'] for y in years])
        r=self.get('/api/comparison?view=years').json;self.assertTrue(all(x['value_cents'] is None for x in r['rows'] if x['year'] in [2019,2031]));self.assertEqual(self.post('/api/property/years',{'year':3000}).status_code,400)
    def test_06_paid_unknown_not_zero(self):
        r=self.get('/api/comparison?view=units&year=2025&metric=paid').json;self.assertTrue(all(x['value_cents'] is None for x in r['rows']))
    def test_07_change_only_two_complete_years(self):
        self.save();r=self.get('/api/comparison?view=years').json;self.assertEqual(r['change']['delta_cents'],90000);self.assertEqual(r['change']['percent'],900.0)
    def test_08_plan_unit_not_actual_payment(self):
        self.assertEqual(self.save(scope='unit',entity_id=1,year=2030,kind='plan',metric='plan_total',value='700.00').status_code,200)
        r=self.get('/api/comparison?view=units&year=2030&kind=plan&metric=plan_total').json;self.assertEqual(next(x for x in r['rows'] if x['id']==1)['value_cents'],70000)
        r=self.get('/api/comparison?view=units&year=2030').json;self.assertTrue(all(x['value_cents'] is None for x in r['rows']))
        self.assertEqual(self.post('/api/property/years',{'year':'2030'}).status_code,400)
    def test_09_unconfirmed_scope_not_plotted(self):
        self.save(scope='building',entity_id=100,year=2025,coverage_confirmed=False,value='99.00');r=self.get('/api/comparison?view=buildings&year=2025').json;one=next(x for x in r['rows'] if x['id']==100);self.assertIsNone(one['value_cents']);self.assertEqual(one['known_subtotal_cents'],9900)

    def test_10_consistent_edits_and_explicit_zero(self):
        self.save(scope='unit',entity_id=1,year=2025,value='0.00')
        r=self.get('/api/comparison?view=units&year=2025').json;self.assertEqual(next(x for x in r['rows'] if x['id']==1)['value_cents'],0)
        r=self.post('/api/property/financials',{'unit_id':1,'year':2025,'values':{'annual_costs_cents':'222.22'},'source_label':'Korrigierte fiktive Quelle','note':''});self.assertEqual(r.status_code,200)
        r=self.get('/api/comparison?view=units&year=2025').json;self.assertEqual(next(x for x in r['rows'] if x['id']==1)['value_cents'],22222)

if __name__=='__main__':unittest.main(verbosity=2)
