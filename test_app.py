"""Integrationstests mit einer getrennten, temporären Testdatenbank."""
import os, tempfile, unittest, io, json, hashlib
from datetime import datetime, timezone, timedelta
TESTDIR=tempfile.TemporaryDirectory()
os.environ['DATA_DIR']=TESTDIR.name
os.environ['APP_PREVIEW']='1'
from app import app, db, now
from werkzeug.security import generate_password_hash

class PortalTest(unittest.TestCase):
    def setUp(self):
        self.c=app.test_client(); self.csrf=self.c.get('/api/session').json['csrf']
        self.post('/api/demo',{'role':'admin'}); self.csrf=self.c.get('/api/session').json['csrf']
    def post(self,path,j):return self.c.post(path,json=j,headers={'X-CSRF-Token':self.csrf})
    def test_01_registration_approval_and_login(self):
        r=self.post('/api/register',{'name':'Test Mitglied','email':'member@example.invalid','address':'Testanschrift 12','password':'SicheresTestpasswort123!'})
        self.assertEqual(r.status_code,200)
        with db() as c: uid=c.execute("SELECT id FROM users WHERE email='member@example.invalid'").fetchone()[0]
        other=app.test_client(); csrf=other.get('/api/session').json['csrf']
        r=other.post('/api/login',json={'email':'member@example.invalid','password':'SicheresTestpasswort123!'},headers={'X-CSRF-Token':csrf});self.assertEqual(r.status_code,200)
        self.assertEqual(other.get('/api/state').status_code,403)
        self.assertEqual(self.post(f'/api/admin/users/{uid}',{'owner_id':None,'can_vote':False}).status_code,200)
        self.assertEqual(other.get('/api/state').status_code,200)
    def test_02_csrf(self):
        self.assertEqual(self.c.post('/api/topics',json={'title':'x','body':'y'}).status_code,403)
    def test_03_vote_and_receipt_duplicate(self):
        end=(datetime.now(timezone.utc)+timedelta(days=2)).isoformat()
        r=self.post('/api/polls',{'title':'Testabstimmung','body':'Unveränderter Testantrag','kind':'opinion','deadline':end});self.assertEqual(r.status_code,200)
        pid=self.c.get('/api/state').json['polls'][0]['id']
        self.assertEqual(self.post(f'/api/polls/{pid}/vote',{'choice':'yes','confirm':True}).status_code,200)
        self.assertEqual(self.post(f'/api/polls/{pid}/vote',{'choice':'no','confirm':True}).status_code,400)
        r=self.c.get(f'/api/polls/{pid}/receipt');self.assertEqual(r.status_code,200);self.assertTrue(r.data.startswith(b'%PDF'))
        r=self.c.get(f'/api/polls/{pid}/report');self.assertTrue(r.data.startswith(b'%PDF'))
        self.assertEqual(self.post(f'/api/polls/{pid}/close',{}).status_code,200)
        self.assertEqual(self.post(f'/api/polls/{pid}/vote',{'choice':'yes','confirm':True}).status_code,400)
    def test_04_document_acl(self):
        r=self.c.post('/api/documents',data={'file':(io.BytesIO(b'Private test'),'Privat.txt'),'audience':'selected','recipients':'[3]'},headers={'X-CSRF-Token':self.csrf},content_type='multipart/form-data')
        self.assertEqual(r.status_code,200)
        did=self.c.get('/api/state').json['documents'][0]['id']
        response=self.c.get(f'/api/documents/{did}/download'); self.assertEqual(response.status_code,200); response.close()
        self.post('/api/demo',{'role':'member'});self.csrf=self.c.get('/api/session').json['csrf']
        self.assertNotIn(did,[d['id'] for d in self.c.get('/api/state').json['documents']])
        self.assertEqual(self.c.get(f'/api/documents/{did}/download').status_code,403)
        self.assertEqual(app.test_client().get(f'/api/documents/{did}/download').status_code,401)
    def test_05_member_permissions(self):
        self.post('/api/demo',{'role':'member'});self.csrf=self.c.get('/api/session').json['csrf']
        self.assertEqual(self.post('/api/settings',{'name':'Test'}).status_code,403)
        self.assertEqual(self.c.get('/api/polls/1/report').status_code,403)
        state=self.c.get('/api/state').json
        self.assertNotIn('address',state['members'][0]);self.assertFalse(state['owners'])
        self.assertEqual(self.post('/api/topics',{'title':'Diskussion','body':'Ein Testbeitrag.'}).status_code,200)
    def test_06_formal_preview_block(self):
        end=(datetime.now(timezone.utc)+timedelta(days=2)).isoformat()
        self.assertEqual(self.post('/api/polls',{'title':'Formal','body':'Antrag','kind':'formal','deadline':end,'attest':True,'register_note':'Test'}).status_code,400)
    def test_07_duplicate_voting_accounts(self):
        self.assertEqual(self.post('/api/admin/users/3',{'owner_id':2,'can_vote':True}).status_code,400)
    def test_08_expiry(self):
        with db() as c:
            cur=c.execute('INSERT INTO polls(title,body,kind,deadline,created,created_by,electorate) VALUES(?,?,?,?,?,?,?)',('Abgelaufen','Antrag','opinion','2020-01-01T00:00:00+00:00',now(),1,json.dumps([dict(c.execute('SELECT * FROM owners WHERE id=1').fetchone())])))
            pid=cur.lastrowid
        self.assertEqual(self.post(f'/api/polls/{pid}/vote',{'choice':'yes','confirm':True}).status_code,400)
    def test_09_password_reset_revokes_sessions(self):
        with db() as c:
            c.execute('INSERT INTO resets(user_id,token_hash,expires) VALUES(?,?,?)',(1,hashlib.sha256(b'test-reset-token').hexdigest(),(datetime.now(timezone.utc)+timedelta(minutes=5)).isoformat()))
        other=app.test_client(); csrf=other.get('/api/session').json['csrf']
        r=other.post('/api/reset',json={'token':'test-reset-token','password':'NeuesSicheresPasswort123!'},headers={'X-CSRF-Token':csrf});self.assertEqual(r.status_code,200)
        self.assertEqual(self.c.get('/api/state').status_code,401)
        csrf=other.get('/api/session').json['csrf']
        self.assertEqual(other.post('/api/reset',json={'token':'test-reset-token','password':'NochmalSicheresPasswort123!'},headers={'X-CSRF-Token':csrf}).status_code,400)

if __name__=='__main__': unittest.main(verbosity=2)
