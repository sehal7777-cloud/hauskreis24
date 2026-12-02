"""Produktiver Authentifizierungspfad mit simuliertem E-Mail-Transport, keine echten E-Mails."""
import os,tempfile,unittest,re,time,io,json
from unittest.mock import patch
from pathlib import Path
TMP=tempfile.TemporaryDirectory();os.environ.update(DATA_DIR=TMP.name,APP_PREVIEW='0',SECRET_KEY='secure-access-tests-only-not-for-real-use-123456789',PUBLIC_URL='https://localhost',LEGAL_READY='1')
from app import app,db,now
from werkzeug.security import generate_password_hash

class SecureAccessTest(unittest.TestCase):
    def setUp(self):
        with db() as c:
            for t in ['management_access','offline_invites','offline_owners','account_deletions','document_fingerprints','document_removals','evidence_history','evidence_reviews','documents','access_sessions','access_otps','access_limits','owner_access','audit','resets','users','property_financials','property_comparison_values','property_statements','property_units','owners']:c.execute('DELETE FROM '+t)
            for i in [1,2]:c.execute('INSERT INTO owners(id,label,address,house,units,verified,email) VALUES(?,?,?,?,?,0,?)',(i,'Testpartei '+str(i),'Testanschrift','Testhaus',str(i),'member@example.test' if i==1 else 'invite@example.test'))
            for i,role,email,oid in [(1,'admin','admin@example.test',None),(2,'management','management@example.test',None),(3,'member','member@example.test',1)]:c.execute('INSERT INTO users(id,name,email,address,password,role,approved,owner_id,created) VALUES(?,?,?,?,?,?,1,?,?)',(i,'Test '+role,email,'Test',generate_password_hash('Testpassword-1234'),role,oid,now()))
            for oid,email in [(1,'member@example.test'),(2,'invite@example.test')]:c.execute('INSERT INTO owner_access VALUES(?,?,1,1,?)',(oid,email,now()))
            c.execute("INSERT INTO property_units(id,code,house,kind,owner_id,created,unit_number) VALUES(1,'Wohnung 1','Testhaus','unit',1,?,1)",(now(),));c.execute("INSERT INTO property_units(id,code,house,kind,owner_id,created,unit_number) VALUES(2,'Wohnung 2','Testhaus','unit',2,?,2)",(now(),))
            c.execute("INSERT INTO property_financials(unit_id,year,values_json,source_label,note,updated) VALUES(2,2024,?,'Test','',?)",(json.dumps({'annual_costs_cents':99999}),now()))
            c.execute("INSERT INTO property_comparison_values(year,scope,entity_id,kind,metric,value_cents,coverage_confirmed,source_label,note,updated) VALUES(2027,'unit',2,'plan','plan_total',88888,1,'Private test source','Private test note',?)",(now(),))
        self.sent=[];self.mail=patch('secure_access.send_security_mail',side_effect=lambda email,subject,text:self.sent.append((email,subject,text)));self.mail.start();self.addCleanup(self.mail.stop)
        self.c=app.test_client();self.csrf=self.get('/api/session').json['csrf']
    def get(self,url,client=None):return (client or self.c).get(url,base_url='https://localhost')
    def post(self,url,j,client=None,csrf=None):return (client or self.c).post(url,json=j,headers={'X-CSRF-Token':csrf or self.csrf},base_url='https://localhost')
    def start(self,email='admin@example.test'):
        r=self.post('/api/login',{'email':email,'password':'Testpassword-1234'});self.assertEqual(r.status_code,200,r.json);return r.json['challenge'],re.search(r'\b\d{8}\b',self.sent[-1][2])[0]
    def login(self,email='admin@example.test'):
        cid,code=self.start(email);r=self.post('/api/access/verify',{'challenge':cid,'code':code});self.assertEqual(r.status_code,200,r.json);self.csrf=self.get('/api/session').json['csrf'];return cid,code
    def test_01_login_first_no_data(self):
        for url in ['/api/state','/api/evidence','/api/comparison','/api/general/report','/api/documents/1/view']:self.assertEqual(self.get(url).status_code,401,url)
        self.assertIsNone(self.get('/api/session').json['user']);self.assertEqual(self.post('/api/demo',{}).status_code,404)
        for path in ['impressum','datenschutz','nutzungsbedingungen']:self.assertEqual(self.get('/rechtliches/'+path).status_code,200)
    def test_02_password_alone_not_session_and_replay(self):
        cid,code=self.start();self.assertIsNone(self.get('/api/session').json['user']);self.assertEqual(self.get('/api/state').status_code,401)
        self.assertEqual(self.post('/api/access/verify',{'challenge':cid,'code':code}).status_code,200);self.csrf=self.get('/api/session').json['csrf'];self.assertEqual(self.get('/api/state').status_code,200)
        self.assertEqual(self.post('/api/access/verify',{'challenge':cid,'code':code}).status_code,400)
    def test_03_five_failed_attempts_locked(self):
        cid,code=self.start();wrong='11111111' if code!='11111111' else '22222222'
        for _ in range(5):self.assertEqual(self.post('/api/access/verify',{'challenge':cid,'code':wrong}).status_code,400)
        self.assertEqual(self.post('/api/access/verify',{'challenge':cid,'code':code}).status_code,400)
        with db() as c:self.assertEqual(c.execute('SELECT attempts FROM access_otps WHERE id=?',(cid,)).fetchone()[0],5)
    def test_04_expiry_and_session_binding(self):
        cid,code=self.start();other=app.test_client();csrf=self.get('/api/session',other).json['csrf'];self.assertEqual(self.post('/api/access/verify',{'challenge':cid,'code':code},other,csrf).status_code,400)
        with db() as c:c.execute('UPDATE access_otps SET expires=?',(time.time()-1,))
        self.assertEqual(self.post('/api/access/verify',{'challenge':cid,'code':code}).status_code,400)
    def test_05_allowlist_registration_no_vote(self):
        r=self.post('/api/register',{'email':'invite@example.test','password':'New-password-123456','name':'Wrong forged name','owner_id':1,'role':'admin','terms':True});self.assertEqual(r.status_code,200,r.json)
        code=re.search(r'\b\d{8}\b',self.sent[-1][2])[0];self.assertEqual(self.post('/api/access/verify',{'challenge':r.json['challenge'],'code':code}).status_code,200)
        u=self.get('/api/session').json['user'];self.assertEqual((u['role'],u['owner_id'],u['can_vote'],u['name']),('member',2,0,'Testpartei 2'))
    def test_06_unknown_email_cannot_register(self):
        r=self.post('/api/register',{'email':'unknown@example.test','password':'New-password-123456','terms':True});self.assertEqual(r.status_code,200);self.assertFalse(self.sent)
        self.assertEqual(self.post('/api/access/verify',{'challenge':r.json['challenge'],'code':'12345678'}).status_code,400)
        with db() as c:self.assertEqual(c.execute('select count(*) from users').fetchone()[0],3)
    def test_07_revoke_immediate(self):
        self.login('member@example.test');self.assertEqual(self.get('/api/state').status_code,200)
        with db() as c:c.execute('UPDATE owner_access SET active=0 WHERE owner_id=1')
        self.assertEqual(self.get('/api/state').status_code,401);self.assertIsNone(self.get('/api/session').json['user'])
    def test_08_idle_logout_server_revocation(self):
        self.login();cookie=self.c.get_cookie('session',domain='localhost').value
        self.post('/api/logout',{});other=app.test_client();other.set_cookie('session',cookie);self.assertEqual(self.get('/api/state',other).status_code,401)
        self.csrf=self.get('/api/session').json['csrf'];self.login()
        with db() as c:c.execute('UPDATE access_sessions SET last_seen=?',(time.time()-1801,))
        self.assertEqual(self.get('/api/state').status_code,401)
    def test_09_management_limited(self):
        self.login('management@example.test');d=self.get('/api/state').json;self.assertFalse(d['property']['financials']);self.assertFalse(d['owners']);self.assertFalse(d['comparison']['values'])
        self.assertEqual(self.get('/api/admin/access').status_code,403);self.assertEqual(self.get('/api/property/units/2/report').status_code,403)
        r=self.c.post('/api/documents',data={'file':(io.BytesIO(__import__('test_support').synthetic_pdf()),'invoice.pdf'),'audience':'all','category':'invoice','document_year':'2024','privacy_checked':'on'},headers={'X-CSRF-Token':self.csrf},base_url='https://localhost');self.assertEqual(r.status_code,200,r.json)
        r=self.c.post('/api/documents',data={'file':(io.BytesIO(b'%PDF-1.4\nTEST'),'private.pdf'),'audience':'unit','unit_id':'2','category':'personal_plan','document_year':'2027','privacy_checked':'on'},headers={'X-CSRF-Token':self.csrf},base_url='https://localhost');self.assertEqual(r.status_code,403)
    def test_10_personal_data_not_global_and_csrf(self):
        self.login('member@example.test');d=self.get('/api/state').json;self.assertEqual({u['id'] for u in d['property']['units']},{1,2});self.assertFalse(next(u for u in d['property']['units'] if u['id']==2)['structure_only']);self.assertEqual(next(u for u in d['property']['units'] if u['id']==2)['owner_id'],2);self.assertTrue(d['property']['financials']);self.assertEqual(self.get('/api/property/units/2/report').status_code,200)
        self.assertEqual(self.c.post('/api/logout',json={},base_url='https://localhost').status_code,403)
    def test_11_reset_invalidates_otp_and_sessions(self):
        self.login();self.post('/api/forgot',{'email':'admin@example.test'});token=re.search(r'reset=([A-Za-z0-9_-]+)',self.sent[-1][2])[1];cid,code=self.start()
        r=self.post('/api/reset',{'token':token,'password':'A-new-secure-password-123'});self.assertEqual(r.status_code,200,r.json);self.csrf=self.get('/api/session').json['csrf'];self.assertEqual(self.post('/api/access/verify',{'challenge':cid,'code':code}).status_code,400)
        with db() as c:self.assertEqual(c.execute('select count(*) from access_sessions').fetchone()[0],0)
        self.assertEqual(self.post('/api/reset',{'token':token,'password':'Another-password-123'}).status_code,400)
    def test_12_fail_closed_mail_and_allowlist_authority(self):
        with patch('secure_access.send_security_mail',side_effect=RuntimeError('test transport unavailable')):self.assertEqual(self.post('/api/login',{'email':'admin@example.test','password':'Testpassword-1234'}).status_code,503)
        self.assertIsNone(self.get('/api/session').json['user']);self.login()
        self.assertEqual(self.post('/api/admin/access/owners/1',{'email':'new@example.test','identity_checked':False}).status_code,400)
        self.assertEqual(self.post('/api/admin/access/owners/1',{'email':'new@example.test','identity_checked':True}).status_code,200)
        with db() as c:self.assertEqual(c.execute('select count(*) from users').fetchone()[0],3)
    def test_13_otp_hash_only_and_rate_limit(self):
        cid,code=self.start()
        with db() as c:r=dict(c.execute('select * from access_otps where id=?',(cid,)).fetchone());self.assertNotIn(code,json.dumps(r))
        for _ in range(4):self.start()
        self.assertEqual(self.post('/api/login',{'email':'admin@example.test','password':'Testpassword-1234'}).status_code,429)
    def test_14_legal_gate_and_personal_plan_requires_unit(self):
        with patch.dict(os.environ,{'LEGAL_READY':'0'}):self.assertEqual(self.post('/api/register',{'email':'invite@example.test','password':'New-password-123456','terms':True}).status_code,503)
        self.login();r=self.c.post('/api/documents',data={'file':(io.BytesIO(b'%PDF-1.4\nTEST'),'plan.pdf'),'audience':'all','category':'personal_plan','document_year':'2027'},headers={'X-CSRF-Token':self.csrf},base_url='https://localhost');self.assertEqual(r.status_code,400)

    def test_15_http_rejected_and_management_disable(self):
        self.assertEqual(self.c.get('/api/session',base_url='http://localhost').status_code,400)
        self.login();self.assertEqual(self.post('/api/admin/access/accounts/1/disable',{}).status_code,400)
        self.assertEqual(self.post('/api/admin/access/accounts/2/disable',{}).status_code,200)
        self.assertEqual(self.post('/api/login',{'email':'management@example.test','password':'Testpassword-1234'}).status_code,400)
    def test_16_explicit_private_file_release(self):
        self.login()
        with db() as c:c.execute("INSERT INTO documents(id,name,stored,size,audience,recipients,created,user_id,unit_id,category) VALUES(10,'Private test.pdf','private-test.pdf',12,'unit','[]',?,1,1,'annual')",(now(),))
        self.assertEqual(self.post('/api/admin/documents/10/release-unit',{'history_checked':False}).status_code,400)
        self.assertEqual(self.post('/api/admin/documents/10/release-unit',{'history_checked':True}).status_code,200)
        with db() as c:r=c.execute('select audience,recipients from documents where id=10').fetchone();self.assertEqual(r['audience'],'unit');self.assertEqual(json.loads(r['recipients']),[3])

    def test_17_real_security_wrapper_resend_mock_transport(self):
        from unittest.mock import MagicMock
        import mail_transport
        response=MagicMock();response.status=200;response.read.return_value=b'{"id":"synthetic-test"}';response.__enter__.return_value=response
        opener=MagicMock();opener.open.return_value=response
        with patch.dict(os.environ,{'MAIL_PROVIDER':'resend','RESEND_API_KEY':'synthetic-test-key','MAIL_SEND_ENABLED':'1','MAIL_FROM':'sender@example.test'}),patch('secure_access.send_security_mail',side_effect=mail_transport.send_text),patch('mail_transport.urllib.request.build_opener',return_value=opener):
            r=self.post('/api/login',{'email':'admin@example.test','password':'Testpassword-1234'});self.assertEqual(r.status_code,200);self.assertEqual(self.get('/api/state').status_code,401)
            payload=json.loads(opener.open.call_args.args[0].data);self.assertEqual(payload['to'],['admin@example.test']);code=re.search(r'\b\d{8}\b',payload['text'])[0]
            self.assertEqual(self.post('/api/access/verify',{'challenge':r.json['challenge'],'code':code}).status_code,200);self.assertEqual(self.get('/api/state').status_code,200)
    def test_18_resend_failure_no_login_and_code_invalidated(self):
        from unittest.mock import MagicMock
        import mail_transport,urllib.error
        opener=MagicMock();opener.open.side_effect=urllib.error.HTTPError('https://api.resend.com/emails',403,'private-error',{},io.BytesIO(b'private-code'))
        with patch.dict(os.environ,{'MAIL_PROVIDER':'resend','RESEND_API_KEY':'synthetic-test-key','MAIL_SEND_ENABLED':'1','MAIL_FROM':'sender@example.test'}),patch('secure_access.send_security_mail',side_effect=mail_transport.send_text),patch('mail_transport.urllib.request.build_opener',return_value=opener):
            r=self.post('/api/login',{'email':'admin@example.test','password':'Testpassword-1234'});self.assertEqual(r.status_code,503);self.assertNotIn('private',str(r.json));self.assertEqual(self.get('/api/state').status_code,401)
        with db() as c:self.assertTrue(all(r[0] for r in c.execute('SELECT used FROM access_otps')))

if __name__=='__main__':unittest.main(verbosity=2)
