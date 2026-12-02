"""Verwaltung per Adminoberfläche freigeben. Nur synthetische Konten und Mock-Mail."""
import unittest,re,json,time,os
from unittest.mock import patch
import test_secure_access as base
from werkzeug.security import check_password_hash
app,db=base.app,base.db
EMAIL='new-management@example.test';PASSWORD='New-management-password-123!'

class ManagementSetupTest(unittest.TestCase):
    setUp=base.SecureAccessTest.setUp
    get=base.SecureAccessTest.get
    post=base.SecureAccessTest.post
    start=base.SecureAccessTest.start
    login=base.SecureAccessTest.login
    def grant(self,**changes):
        data={'name':'Synthetic Management','email':EMAIL,'identity_checked':True};data.update(changes);return self.post('/api/admin/access/management',data)
    def newcomer(self):
        c=app.test_client();token=c.get('/api/session',base_url='https://localhost').json['csrf'];return c,token
    def reg(self,client,token,**changes):
        data={'portal':'management','email':EMAIL,'password':PASSWORD,'terms':True};data.update(changes);return self.post('/api/register',data,client=client,csrf=token)
    def verify(self,client,token,cid,code):return self.post('/api/access/verify',{'challenge':cid,'code':code},client=client,csrf=token)
    def code(self):return re.search(r'\b\d{8}\b',self.sent[-1][2])[0]
    def prepare(self):
        self.login();self.assertEqual(self.grant().status_code,200);c,t=self.newcomer();r=self.reg(c,t);self.assertEqual(r.status_code,200);return c,t,r.json['challenge'],self.code()
    def test_01_grant_no_account_no_mail_no_password(self):
        self.login();before=len(self.sent);r=self.grant();self.assertEqual(r.status_code,200,r.json);self.assertEqual(len(self.sent),before)
        with db() as c:self.assertIsNone(c.execute('SELECT id FROM users WHERE email=?',(EMAIL,)).fetchone());self.assertEqual(c.execute('SELECT active FROM management_access WHERE email=?',(EMAIL,)).fetchone()[0],1)
    def test_02_admin_only_and_csrf(self):
        self.assertEqual(self.grant().status_code,401);self.login('member@example.test');self.assertEqual(self.grant().status_code,403);self.login('management@example.test');self.assertEqual(self.grant().status_code,403);self.login()
        self.assertEqual(self.c.post('/api/admin/access/management',json={'email':EMAIL},base_url='https://localhost').status_code,403)
    def test_03_existing_admin_and_owner_never_replaced(self):
        self.login()
        with db() as c:before=[tuple(r) for r in c.execute('SELECT * FROM users ORDER BY id')]
        for email in ['admin@example.test','MEMBER@example.test','management@example.test']:self.assertEqual(self.grant(email=email).status_code,409)
        with db() as c:self.assertEqual(before,[tuple(r) for r in c.execute('SELECT * FROM users ORDER BY id')])
        self.assertEqual(self.get('/api/admin/access').status_code,200)
    def test_04_activation_self_password_role_fixed_no_vote(self):
        c,t,cid,code=self.prepare()
        with db() as con:
            self.assertIsNone(con.execute('SELECT id FROM users WHERE email=?',(EMAIL,)).fetchone());payload=con.execute('SELECT payload FROM access_otps WHERE id=?',(cid,)).fetchone()[0];self.assertNotIn(PASSWORD,payload);self.assertNotIn(code,payload)
        self.assertEqual(self.verify(c,t,cid,code).status_code,200)
        u=c.get('/api/session',base_url='https://localhost').json['user'];self.assertEqual((u['name'],u['role'],u['owner_id'],u['can_vote']),('Synthetic Management','management',None,0))
        self.assertEqual(c.get('/api/admin/access',base_url='https://localhost').status_code,403);self.assertEqual(c.get('/api/state',base_url='https://localhost').json['topics'],[])
        self.assertEqual(self.get('/api/admin/access').status_code,200)
        with db() as con:self.assertTrue(check_password_hash(con.execute('SELECT password FROM users WHERE email=?',(EMAIL,)).fetchone()[0],PASSWORD))
    def test_05_unknown_email_generic_no_send(self):
        c,t=self.newcomer();before=len(self.sent);r=self.reg(c,t);self.assertEqual(r.status_code,200);self.assertEqual(len(self.sent),before);self.assertTrue(r.json['otp_required'])
        self.assertEqual(self.verify(c,t,r.json['challenge'],'11111111').status_code,400)
    def test_06_owner_allowlist_not_management_invite(self):
        c,t=self.newcomer();before=len(self.sent);self.assertEqual(self.reg(c,t,email='invite@example.test',role='management').status_code,200);self.assertEqual(len(self.sent),before)
    def test_07_grant_expiry_rechecked_at_verify(self):
        c,t,cid,code=self.prepare()
        with db() as con:con.execute('UPDATE management_access SET expires=?',(time.time()-1,))
        self.assertEqual(self.verify(c,t,cid,code).status_code,400)
    def test_08_revocation_invalidates_outstanding_code(self):
        c,t,cid,code=self.prepare();self.assertEqual(self.post('/api/admin/access/management/revoke',{'email':EMAIL,'confirm':True}).status_code,200);self.assertEqual(self.verify(c,t,cid,code).status_code,400)
    def test_09_regrant_invalidates_previous_code(self):
        c,t,cid,code=self.prepare();self.assertEqual(self.grant(name='Corrected Synthetic Management').status_code,200);self.assertEqual(self.verify(c,t,cid,code).status_code,400)
        r=self.reg(c,t);self.assertEqual(self.verify(c,t,r.json['challenge'],self.code()).status_code,200);self.assertEqual(c.get('/api/session',base_url='https://localhost').json['user']['name'],'Corrected Synthetic Management')
    def test_10_browser_binding_and_attempt_limit(self):
        c,t,cid,code=self.prepare();other,ot=self.newcomer();self.assertEqual(self.verify(other,ot,cid,code).status_code,400)
        wrong='11111111' if code!='11111111' else '22222222'
        for _ in range(5):self.assertEqual(self.verify(c,t,cid,wrong).status_code,400)
        self.assertEqual(self.verify(c,t,cid,code).status_code,400)
    def test_11_otp_expiry(self):
        c,t,cid,code=self.prepare()
        with db() as con:con.execute('UPDATE access_otps SET expires=? WHERE id=?',(time.time()-1,cid))
        self.assertEqual(self.verify(c,t,cid,code).status_code,400)
    def test_12_mail_failure_fail_closed(self):
        self.login();self.grant();c,t=self.newcomer()
        with patch('secure_access.send_security_mail',side_effect=RuntimeError('synthetic failure')):self.assertEqual(self.reg(c,t).status_code,503)
        with db() as con:self.assertIsNone(con.execute('SELECT id FROM users WHERE email=?',(EMAIL,)).fetchone());self.assertEqual(con.execute("SELECT used FROM access_otps WHERE purpose='management_register'").fetchone()[0],1)
    def test_13_validation_and_casefold(self):
        self.login()
        for changes in [{'name':''},{'name':'x'*201},{'name':True},{'email':''},{'email':'not-an-email'},{'identity_checked':False},{'identity_checked':1}]:self.assertEqual(self.grant(**changes).status_code,400,changes)
        self.assertEqual(self.grant(email=EMAIL.upper()).status_code,200)
        with db() as con:self.assertEqual(con.execute('SELECT email FROM management_access').fetchone()[0],EMAIL)
    def test_14_invitations_admin_only_and_hidden_after_activation(self):
        c,t,cid,code=self.prepare();self.assertEqual(self.get('/api/admin/access').json['management_invitations'][0]['email'],EMAIL);self.assertEqual(c.get('/api/admin/access',base_url='https://localhost').status_code,401)
        self.verify(c,t,cid,code);self.assertEqual(self.get('/api/admin/access').json['management_invitations'],[]);t=c.get('/api/session',base_url='https://localhost').json['csrf'];self.assertEqual(self.verify(c,t,cid,code).status_code,400)
    def test_15_legal_gate_password_and_terms(self):
        self.login();self.grant();c,t=self.newcomer()
        with patch.dict(os.environ,{'LEGAL_READY':'0'}):self.assertEqual(self.reg(c,t).status_code,503)
        self.assertEqual(self.reg(c,t,password='short').status_code,400);self.assertEqual(self.reg(c,t,terms=False).status_code,400)
    def test_16_no_admin_role_from_client_payload(self):
        self.login();self.grant();c,t=self.newcomer();r=self.reg(c,t,role='admin',owner_id=1,can_vote=True,name='Fake admin');self.assertEqual(self.verify(c,t,r.json['challenge'],self.code()).status_code,200)
        u=c.get('/api/session',base_url='https://localhost').json['user'];self.assertEqual(u['role'],'management');self.assertIsNone(u['owner_id']);self.assertEqual(u['can_vote'],0);self.assertEqual(u['name'],'Synthetic Management')
    def test_17_owners_and_management_grants_do_not_overlap(self):
        self.login();self.assertEqual(self.grant(email='invite@example.test').status_code,409);self.assertEqual(self.grant().status_code,200)
        self.assertEqual(self.post('/api/admin/access/owners/2',{'email':EMAIL,'identity_checked':True}).status_code,409)
    def test_18_revoke_requires_confirmation_existing_account_untouched(self):
        self.login();self.grant();self.assertEqual(self.post('/api/admin/access/management/revoke',{'email':EMAIL,'confirm':False}).status_code,400);self.assertEqual(self.post('/api/admin/access/management/revoke',{'email':'admin@example.test','confirm':True}).status_code,409)
        self.assertEqual(self.get('/api/admin/access').status_code,200)
    def test_19_manager_grant_cannot_activate_owner(self):
        self.login();self.grant();c,t=self.newcomer();before=len(self.sent);r=self.reg(c,t,portal='owner');self.assertEqual(r.status_code,200);self.assertEqual(len(self.sent),before)
    def test_20_later_login_still_password_plus_otp(self):
        c,t,cid,code=self.prepare();self.verify(c,t,cid,code);new,nt=self.newcomer();r=self.post('/api/login',{'email':EMAIL,'password':PASSWORD,'portal':'management'},client=new,csrf=nt);self.assertTrue(r.json['otp_required']);self.assertIsNone(new.get('/api/session',base_url='https://localhost').json['user'])

if __name__=='__main__':unittest.main(verbosity=2)
