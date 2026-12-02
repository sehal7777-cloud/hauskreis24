"""Belegzuordnung mit fiktiven Kontobuchungen und simulierten Rollen."""
import os,tempfile,json,unittest,io
from pathlib import Path
TMP=tempfile.TemporaryDirectory();os.environ.update(DATA_DIR=TMP.name,APP_PREVIEW='0',SECRET_KEY='test-evidence-only-never-use-in-production')
Path(TMP.name,'maintenance_archive.json').write_text(json.dumps({'entries':[{'key':'test-ledger','year':2024,'cents':12345,'title':'Fiktive Prüfung','unit_numbers':[1],'buildings':['Testhaus']}],'note':'Fiktiver Test'}))
from app import app,db,now
from test_support import isolate_legacy_auth
isolate_legacy_auth(app)
from werkzeug.security import generate_password_hash
class EvidenceTest(unittest.TestCase):
    def setUp(self):
        with db() as c:
            for t in ['evidence_history','evidence_reviews','documents','audit','users','limits']:c.execute('DELETE FROM '+t)
            for i,role in [(1,'admin'),(2,'management'),(3,'member')]:c.execute('INSERT INTO users(id,name,email,address,password,role,approved,created) VALUES(?,?,?,?,?,?,1,?)',(i,'Test',role+'@example.test','Test',generate_password_hash('Testpassword1234'),role,now()))
            for i,category,audience in [(1,'invoice','all'),(2,'annual','selected')]:c.execute('INSERT INTO documents(id,name,stored,size,audience,recipients,created,user_id,category) VALUES(?,?,?,?,?,?,?,?,?)',(i,'Test.pdf','test.pdf',20,audience,'[]',now(),1,category))
        self.c=app.test_client();self.csrf=self.get('/api/session').json['csrf'];self.login('admin')
    def get(self,p):return self.c.get(p,base_url='https://localhost')
    def post(self,p,j):return self.c.post(p,json=j,headers={'X-CSRF-Token':self.csrf},base_url='https://localhost')
    def login(self,role):self.post('/api/login',{'email':role+'@example.test','password':'Testpassword1234'});self.csrf=self.get('/api/session').json['csrf']
    def test_01_missing_not_fraud(self):
        r=self.get('/api/evidence').json['entries'][0];self.assertIsNone(r['document']);self.assertIn('Originalrechnung fehlt',r['comparison_note'])
    def test_02_invoice_association_and_history(self):
        j={'document_id':1,'invoice_total':'123.45','status':'attached','note':'Original vorhanden'};self.assertEqual(self.post('/api/evidence/test-ledger/review',j).status_code,200)
        r=self.get('/api/evidence').json['entries'][0];self.assertEqual(r['document']['id'],1);self.assertIn('stimmt',r['comparison_note']);self.assertEqual(len(self.get('/api/evidence/test-ledger/history').json['entries']),1)
        j['invoice_total']='140.00';j['status']='clarify';self.post('/api/evidence/test-ledger/review',j);self.assertIn('kein Betrugsnachweis',self.get('/api/evidence').json['entries'][0]['comparison_note']);self.assertEqual(len(self.get('/api/evidence/test-ledger/history').json['entries']),2)
    def test_03_statement_not_invoice(self):self.assertEqual(self.post('/api/evidence/test-ledger/review',{'document_id':2,'status':'attached'}).status_code,400)
    def test_04_review_needs_actual_check(self):
        j={'document_id':1,'status':'reviewed','note':'Original manuell abgeglichen'};self.assertEqual(self.post('/api/evidence/test-ledger/review',j).status_code,400);j['human_checked']=True;self.assertEqual(self.post('/api/evidence/test-ledger/review',j).status_code,200)
    def test_05_owner_can_review(self):
        self.login('member');self.assertEqual(self.get('/api/evidence').status_code,200);self.assertEqual(self.post('/api/evidence/test-ledger/review',{'status':'clarify'}).status_code,200)
    def test_06_no_fake_invoice_amount_without_file(self):self.assertEqual(self.post('/api/evidence/test-ledger/review',{'status':'clarify','invoice_total':'99.00'}).status_code,400)
if __name__=='__main__':unittest.main(verbosity=2)
