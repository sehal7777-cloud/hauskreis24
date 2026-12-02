"""Getrennte Integrationstests für Wohnungsspiegel und Dokumentrechte."""
import os,tempfile,unittest,io,json
TEMP=tempfile.TemporaryDirectory();os.environ['DATA_DIR']=TEMP.name;os.environ['APP_PREVIEW']='1'
from app import app,db,now
from property_module import cents

class PropertyTest(unittest.TestCase):
    def setUp(self):
        self.c=app.test_client();self.csrf=self.c.get('/api/session').json['csrf'];self.post('/api/demo',{'role':'admin'});self.csrf=self.c.get('/api/session').json['csrf']
    def post(self,path,j):return self.c.post(path,json=j,headers={'X-CSRF-Token':self.csrf})
    def member(self):self.post('/api/demo',{'role':'member'});self.csrf=self.c.get('/api/session').json['csrf']
    def upload(self,**kw):
        data={'file':(io.BytesIO(b'Private unit content '+os.urandom(12)),'Test-Wohnung.txt'),'audience':'all','recipients':'[]','privacy_checked':'on'};data.update(kw)
        return self.c.post('/api/documents',data=data,headers={'X-CSRF-Token':self.csrf},content_type='multipart/form-data')
    def base_record(self,**kw):
        j={'title':'Testmaßnahme','unit_id':1,'category':'repair','status':'completed','record_date':'2026-04-01','contractor':'Testbetrieb','invoiced':'100.25'};j.update(kw);return j
    def test_01_member_all_structure_and_actual_data(self):
        self.member();s=self.c.get('/api/state').json
        self.assertEqual({u['id'] for u in s['property']['units']},set(range(1,10)))
        self.assertTrue(all(r['unit_id'] in [None,*range(1,10)] for r in s['property']['records']))
        self.assertTrue(all(a['unit_id'] in range(1,10) for a in s['property']['allocations']))
        self.assertTrue(all(x['unit_id'] in range(1,10) for x in s['property']['statements']))
        self.assertIn(1,[d['unit_id'] for d in s['documents'] if d['unit_id']])
    def test_02_private_pdf_acl(self):
        self.member();self.assertEqual(self.c.get('/api/property/units/1/report').status_code,200)
        r=self.c.get('/api/property/units/2/report');self.assertEqual(r.status_code,200);self.assertTrue(r.data.startswith(b'%PDF'))
        self.assertEqual(app.test_client().get('/api/property/units/2/report').status_code,401)
    def test_03_unit_document_cannot_be_public(self):
        self.assertEqual(self.upload(unit_id='1',document_year='2025',category='annual').status_code,200)
        d=self.c.get('/api/state').json['documents'][0];self.assertEqual(d['audience'],'unit');self.assertEqual(json.loads(d['recipients']),[1])
        self.member();self.assertEqual(self.c.get(f'/api/documents/{d["id"]}/download').status_code,200)
    def test_04_annual_requires_unit_and_year(self):
        self.assertEqual(self.upload(category='annual',document_year='2025').status_code,400)
        self.assertEqual(self.upload(category='annual',unit_id='1').status_code,400)
    def test_05_exact_money_and_validation(self):
        r=self.post('/api/property/records',self.base_record(invoiced='0.10'));self.assertEqual(r.status_code,200)
        with db() as c:v=c.execute('SELECT invoiced_cents FROM property_records WHERE id=?',(r.json['id'],)).fetchone()[0]
        self.assertEqual(v,10)
        for v in ['-1','0.001','NaN','Infinity','1.234,56']:
            self.assertEqual(self.post('/api/property/records',self.base_record(invoiced=v)).status_code,400)
        self.assertEqual(self.post('/api/property/records',self.base_record(paid='101')).status_code,400)
    def test_06_duplicate_invoice(self):
        j=self.base_record(invoice_number='EINMAL-0001');self.assertEqual(self.post('/api/property/records',j).status_code,200)
        self.assertEqual(self.post('/api/property/records',dict(j,unit_id=2)).status_code,400)
    def test_07_allocation_ceiling_and_no_auto_distribution(self):
        r=self.post('/api/property/records',self.base_record(unit_id=None,title='Gemeinschaft Test'));rid=r.json['id']
        j={'unit_id':1,'record_id':rid,'amount':'60.00','basis':'Geprüfter Test-Verteilungsschlüssel','reviewed':True}
        self.assertEqual(self.post('/api/property/allocations',j).status_code,200)
        self.assertEqual(self.post('/api/property/allocations',dict(j,unit_id=2,amount='41')).status_code,400)
        self.assertEqual(self.post('/api/property/allocations',dict(j,unit_id=2,amount='40.25')).status_code,200)
        # Updating the same allocation replaces, not duplicates.
        self.assertEqual(self.post('/api/property/allocations',dict(j,amount='59')).status_code,200)
        with db() as c:self.assertEqual(c.execute('SELECT COUNT(*) FROM property_allocations WHERE record_id=? AND unit_id=1',(rid,)).fetchone()[0],1)
        self.assertEqual(self.post('/api/property/records/'+str(rid),self.base_record(unit_id=None,invoiced='50')).status_code,400)
    def test_08_unit_invoice_not_allocatable(self):
        r=self.post('/api/property/records',self.base_record());self.assertEqual(self.post('/api/property/allocations',{'unit_id':2,'record_id':r.json['id'],'amount':'1','basis':'Ausreichender Prüfvermerk','reviewed':True}).status_code,400)
    def test_09_statement_upsert(self):
        j={'unit_id':1,'year':2024,'costs':'1000.10','advances':'900','status':'draft'}
        self.assertEqual(self.post('/api/property/statements',j).status_code,200)
        self.assertEqual(self.post('/api/property/statements',dict(j,costs='1050.20')).status_code,200)
        with db() as c:
            rs=c.execute('SELECT * FROM property_statements WHERE unit_id=1 AND year=2024').fetchall();self.assertEqual(len(rs),1);self.assertEqual(rs[0]['costs_cents'],105020)
    def test_10_member_content_edit(self):
        self.member()
        self.assertEqual(self.post('/api/property/records',self.base_record()).status_code,200)
        r=self.post('/api/property/units',{'code':'X','house':'Y'});self.assertEqual(r.status_code,200)
        with db() as c:c.execute('DELETE FROM property_units WHERE id=?',(r.json['id'],))
        self.assertEqual(self.post('/api/property/statements',{'unit_id':2,'year':2026,'costs':'1','advances':'1','status':'draft'}).status_code,200)
    def test_11_record_document_scope(self):
        with db() as c:rid=c.execute('SELECT id FROM property_records WHERE unit_id=1 LIMIT 1').fetchone()[0]
        self.assertEqual(self.upload(unit_id='2',record_id=str(rid)).status_code,400)
        self.assertEqual(self.upload(unit_id='1',record_id=str(rid)).status_code,200)
    def test_12_new_member_no_historical_documents(self):
        self.upload(unit_id='2',category='annual',document_year='2025');did=self.c.get('/api/state').json['documents'][0]['id']
        from werkzeug.security import generate_password_hash
        with db() as c:
            cur=c.execute('INSERT INTO users(name,email,address,password,approved,owner_id,created) VALUES(?,?,?,?,1,2,?)',('Neues Testkonto','new@example.invalid','Testadresse',generate_password_hash('EinSicheresPasswort123!'),now()));uid=cur.lastrowid
        new=app.test_client();token=new.get('/api/session').json['csrf'];new.post('/api/login',json={'email':'new@example.invalid','password':'EinSicheresPasswort123!'},headers={'X-CSRF-Token':token})
        self.assertEqual(new.get('/api/documents/'+str(did)+'/download').status_code,200)
        self.assertEqual({u['id'] for u in new.get('/api/state').json['property']['units']},set(range(1,10)))

if __name__=='__main__':unittest.main(verbosity=2)
