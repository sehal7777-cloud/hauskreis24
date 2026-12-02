"""Hierarchie und persönliche Kontowerte mit rein fiktiven Testdaten."""
import os,tempfile,unittest,json
TEMP=tempfile.TemporaryDirectory();os.environ['DATA_DIR']=TEMP.name;os.environ['APP_PREVIEW']='0';os.environ['SECRET_KEY']='test-hierarchy-secret-not-for-use-0123456789abcdef'
from app import app,db,now
from test_support import isolate_legacy_auth
isolate_legacy_auth(app)
from werkzeug.security import generate_password_hash

class HousingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with db() as c:
            for i in [1,2]:c.execute('INSERT INTO owners(id,label,address,house,units,verified) VALUES(?,?,?,?,?,0)',(i,'Testpartei '+str(i),'Testanschrift','Dresdner Straße 2',str(i)))
            for i,role,oid in [(1,'admin',None),(2,'member',1)]:c.execute('INSERT INTO users(id,name,email,address,password,role,approved,owner_id,created) VALUES(?,?,?,?,?,?,1,?,?)',(i,'Test',role+'@example.test','Test',generate_password_hash('Testpasswort-123'),role,oid,now()))
            c.execute("INSERT INTO property_units(id,code,house,kind,note,created) VALUES(100,'Dresdner Straße 2','Dresdner Straße 2','house','Hausakte',?)",(now(),))
            for i in [1,2]:c.execute("INSERT INTO property_units(id,code,house,kind,parent_id,owner_id,created) VALUES(?,?,?,'unit',100,?,?)",(i,'Testwohnung '+str(i),'Dresdner Straße 2',i,now()))
    def setUp(self):
        self.c=app.test_client();self.csrf=self.c.get('/api/session',base_url='https://localhost').json['csrf'];self.login('admin')
    def post(self,path,data):return self.c.post(path,json=data,headers={'X-CSRF-Token':self.csrf},base_url='https://localhost')
    def login(self,role):
        self.post('/api/login',{'email':role+'@example.test','password':'Testpasswort-123'});self.csrf=self.c.get('/api/session',base_url='https://localhost').json['csrf']
    def save(self,uid=1,**kw):
        data={'unit_id':uid,'year':2025,'values':{'annual_costs_cents':'1234.56','advance_ist_cents':None},'source_label':'Fiktive Testabrechnung','note':'Keine echten Werte'};data.update(kw);return self.post('/api/property/financials',data)
    def test_01_missing_not_zero(self):
        self.assertEqual(self.save().status_code,200)
        p=self.c.get('/api/state',base_url='https://localhost').json['property'];row=next(x for x in p['financials'] if x['unit_id']==1);self.assertEqual(row['values']['annual_costs_cents'],123456);self.assertIsNone(row['values']['advance_ist_cents'])
    def test_02_private_acl_and_parent(self):
        self.save(2);self.login('member');p=self.c.get('/api/state',base_url='https://localhost').json['property']
        self.assertEqual({u['id'] for u in p['units']},{1,2,100});self.assertTrue(any(f['unit_id']==2 for f in p['financials']));self.assertEqual(self.c.get('/api/property/units/2/report',base_url='https://localhost').status_code,200)
        self.assertEqual(self.save(1).status_code,200)
    def test_03_no_financials_for_house(self):self.assertEqual(self.save(100).status_code,400)
    def test_04_precise_values_and_validation(self):
        self.assertEqual(self.save(values={'annual_costs_cents':'0.00'}).status_code,200)
        self.assertEqual(self.save(values={'annual_costs_cents':'12.123'}).status_code,400)
        self.assertEqual(self.save(values={'annual_costs_cents':1234}).status_code,400)
        self.assertEqual(self.save(values={'invented':'1.00'}).status_code,400)
    def test_05_financial_report(self):
        self.save();r=self.c.get('/api/property/units/1/report',base_url='https://localhost');self.assertEqual(r.status_code,200)
        import io
        from pypdf import PdfReader
        text=' '.join(p.extract_text() for p in PdfReader(io.BytesIO(r.data)).pages)
        self.assertIn('1.234,56',text);self.assertIn('Fiktive Testabrechnung',text);self.assertIn('kein unabhängiger Bank',text)
    def test_06_layout(self):
        from pathlib import Path
        layout=json.loads((Path(__file__).parent/'freigegebene_daten/hausstruktur.json').read_text());self.assertEqual(len(layout),9);self.assertTrue(all(len(h['units'])==8 for h in layout));self.assertEqual(sum(len(h['units']) for h in layout),72)
        self.assertNotIn('owner_id',json.dumps(layout));self.assertNotIn('254/',json.dumps(layout))
        allunits=[u['unit_number'] for h in layout for u in h['units']];self.assertEqual(sorted(allunits),list(range(1,73)))
        home=next(h for h in layout if h['address']=='Friedrichstraße 22');u=next(u for u in home['units'] if u['unit_number']==16);self.assertEqual((u['floor'],u['position']),('3. Obergeschoss','rechts'))

    def test_07_inline_document_acl(self):
        from app import UPLOAD
        (UPLOAD/'test-inline.txt').write_text('Nur diese Wohnung')
        with db() as c:
            cur=c.execute("INSERT INTO documents(name,stored,size,audience,recipients,created,user_id,unit_id,category) VALUES('Test.txt','test-inline.txt',20,'unit','[2]',?,1,1,'report')",(now(),));did=cur.lastrowid
            cur=c.execute("INSERT INTO documents(name,stored,size,audience,recipients,created,user_id,unit_id,category) VALUES('Privat.txt','test-inline.txt',20,'unit','[2]',?,1,2,'report')",(now(),));other=cur.lastrowid
        response=self.c.get(f'/api/documents/{did}/view',base_url='https://localhost');self.assertEqual(response.status_code,200);response.close()
        self.login('member');response=self.c.get(f'/api/documents/{did}/view',base_url='https://localhost');self.assertEqual(response.status_code,200);response.close()
        self.assertEqual(self.c.get(f'/api/documents/{other}/view',base_url='https://localhost').status_code,200)
        self.assertEqual(app.test_client().get(f'/api/documents/{did}/view',base_url='https://localhost').status_code,401)

if __name__=='__main__':unittest.main(verbosity=2)
