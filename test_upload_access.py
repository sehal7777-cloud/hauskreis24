"""Berechtigungen, Dubletten und persönliche Offline-Codes. Nur synthetische Konten."""
import unittest,io,json,time,hashlib,secrets
from pathlib import Path
import test_secure_access as base
TMP,app,db,now=base.TMP,base.app,base.db,base.now
class UploadAccessTest(unittest.TestCase):
    setUp=base.SecureAccessTest.setUp
    get=base.SecureAccessTest.get
    post=base.SecureAccessTest.post
    start=base.SecureAccessTest.start
    login=base.SecureAccessTest.login
    def upload(self,content=None,**kw):
        data={'file':(io.BytesIO(content or __import__('test_support').synthetic_pdf()),'test.pdf'),'audience':'all','category':'invoice','document_year':'2025','privacy_checked':'on'};data.update(kw)
        return self.c.post('/api/documents',data=data,headers={'X-CSRF-Token':self.csrf},base_url='https://localhost')
    def logout(self):
        self.post('/api/logout',{});self.csrf=self.get('/api/session').json['csrf']
    def make_offline(self):
        self.login()
        with db() as c:c.execute('DELETE FROM owner_access WHERE owner_id=2');c.execute("UPDATE owners SET email='' WHERE id=2")
        r=self.post('/api/admin/access/owners/2/offline-code',{'identity_checked':True});self.assertEqual(r.status_code,200,r.json);return r.json
    def activate(self,r,**kw):
        j={k:r[k] for k in ['login_name','invitation','code']};j.update(password='Personal-very-long-password!',terms=True);j.update(kw);return self.post('/api/access/offline/activate',j)
    def test_01_upload_owner_deletes_management_upload_only(self):
        self.login('member@example.test');self.assertEqual(self.upload().status_code,200);did=self.get('/api/state').json['documents'][0]['id']
        self.logout();self.login('management@example.test');response=self.get(f'/api/documents/{did}/download');self.assertEqual(response.status_code,403);response.close();self.assertEqual(self.post(f'/api/documents/{did}/delete',{'confirm':True}).status_code,403);self.assertEqual(self.post(f'/api/admin/documents/{did}/edit',{'name':'changed.pdf'}).status_code,403)
        self.assertEqual(self.upload().status_code,200);own=self.get('/api/state').json['documents'][0]['id'];self.assertEqual(self.post(f'/api/documents/{own}/delete',{'confirm':True}).status_code,403)
        self.logout();self.login('member@example.test');self.assertEqual(self.post(f'/api/documents/{did}/delete',{'confirm':True}).status_code,200);self.assertEqual(self.get(f'/api/documents/{did}/view').status_code,404)
    def test_02_admin_edits_and_deletes_other_upload(self):
        self.login('member@example.test');self.upload();d=self.get('/api/state').json['documents'][0];self.logout();self.login()
        self.assertEqual(self.post(f'/api/admin/documents/{d["id"]}/edit',{'name':'Korrektur.pdf','document_year':2026}).status_code,200)
        self.assertEqual(self.post(f'/api/admin/documents/{d["id"]}/edit',{'name':'Korrektur.exe'}).status_code,400)
        with db() as c:self.assertEqual(c.execute('select user_id from documents where id=?',(d['id'],)).fetchone()[0],3)
        self.assertEqual(self.post(f'/api/documents/{d["id"]}/delete',{'confirm':True}).status_code,200)
    def test_03_duplicate_same_bytes_different_name_and_account(self):
        self.login();content=b'%PDF-1.4\nidentical-test';self.assertEqual(self.upload(content).status_code,200);self.logout();self.login('member@example.test')
        r=self.upload(content,file=(io.BytesIO(content),'other-name.pdf'));self.assertEqual(r.status_code,409);self.assertNotIn('stored',r.json)
        with db() as c:self.assertEqual(c.execute('select count(*) from documents').fetchone()[0],1)
    def test_04_private_own_never_shared_and_other_unit_denied(self):
        self.login('member@example.test');self.assertEqual(self.upload(unit_id='1',category='personal_plan',document_year='2026').status_code,200)
        d=self.get('/api/state').json['documents'][0];self.assertEqual(d['audience'],'unit');self.assertEqual(json.loads(d['recipients']),[3]);self.assertEqual(self.upload(unit_id='2',category='personal_plan',document_year='2026').status_code,403)
        self.logout();self.login('management@example.test');self.assertFalse(self.get('/api/state').json['documents']);self.assertEqual(self.get(f'/api/documents/{d["id"]}/view').status_code,403)
    def test_05_shared_privacy_confirmation_required(self):
        self.login('member@example.test');self.assertEqual(self.upload(privacy_checked='').status_code,400);self.assertEqual(self.upload(audience='selected',recipients='[1]').status_code,403)
    def test_06_management_cannot_change_reviews_or_central_values(self):
        self.login('management@example.test')
        for url,j in [('/api/evidence/any/review',{'status':'clarify'}),('/api/property/units',{}),('/api/property/financials',{}),('/api/comparison/values',{}),('/api/settings',{}),('/api/admin/access/owners/2/offline-code',{'identity_checked':True})]:self.assertEqual(self.post(url,j).status_code,403,url)
    def test_07_offline_activation_only_once_sets_own_password_no_session(self):
        r=self.make_offline();self.logout();self.assertEqual(self.activate(r).status_code,200);self.assertIsNone(self.get('/api/session').json['user']);self.assertEqual(self.activate(r).status_code,400)
        ans=self.post('/api/login',{'email':r['login_name'],'password':'Personal-very-long-password!'});self.assertEqual(ans.status_code,200);self.assertTrue(ans.json['offline_login']);self.csrf=self.get('/api/session').json['csrf'];u=self.get('/api/session').json['user'];self.assertEqual((u['owner_id'],u['role'],u['can_vote']),(2,'member',0))
        self.assertEqual(self.get('/api/admin/access').status_code,403);self.assertEqual(len(self.sent),1) # Only the initial admin OTP.
        self.assertTrue(all(u['owner_id']==2 or u.get('structure_only') for u in self.get('/api/state').json['property']['units']))
    def test_08_email_or_unchecked_owner_no_offline_bypass(self):
        self.login();self.assertEqual(self.post('/api/admin/access/owners/2/offline-code',{'identity_checked':True}).status_code,400);self.assertEqual(self.post('/api/admin/access/owners/2/offline-code',{'identity_checked':False}).status_code,400)
        self.logout();self.assertEqual(self.post('/api/login',{'email':'admin@example.test','password':'Testpassword-1234'}).json['otp_required'],True);self.assertEqual(self.get('/api/state').status_code,401)
    def test_09_offline_attempt_limit_and_expiry(self):
        r=self.make_offline();self.logout()
        for _ in range(5):self.assertEqual(self.activate(r,code='wrong').status_code,400)
        self.assertEqual(self.activate(r).status_code,400)
        with db() as c:c.execute('UPDATE offline_invites SET attempts=0,expires=?',(time.time()-1,))
        self.assertEqual(self.activate(r).status_code,400)
    def test_10_offline_reset_revokes_and_old_code_fails(self):
        r=self.make_offline();self.assertEqual(self.activate(r).status_code,200);self.logout();self.post('/api/login',{'email':r['login_name'],'password':'Personal-very-long-password!'});self.csrf=self.get('/api/session').json['csrf'];cookie=self.c.get_cookie('session',domain='localhost').value;self.logout();self.login()
        new=self.post('/api/admin/access/owners/2/offline-code',{'identity_checked':True}).json;self.assertEqual(self.activate(r).status_code,400);self.assertEqual(self.activate(new,password='Replacement-password-1234!').status_code,200);self.logout()
        self.assertEqual(self.post('/api/login',{'email':r['login_name'],'password':'Personal-very-long-password!'}).status_code,400);self.assertEqual(self.post('/api/login',{'email':r['login_name'],'password':'Replacement-password-1234!'}).status_code,200)
        other=app.test_client();other.set_cookie('session',cookie);self.assertEqual(self.get('/api/state',other).status_code,401)
    def test_11_revoke_pending_offline_and_removed_account(self):
        r=self.make_offline();self.post('/api/admin/access/owners/2/revoke',{});self.assertEqual(self.activate(r).status_code,400)
        r=self.post('/api/admin/access/owners/2/offline-code',{'identity_checked':True}).json;self.assertEqual(self.activate(r).status_code,200)
        with db() as c:uid=c.execute('SELECT user_id FROM offline_owners WHERE owner_id=2').fetchone()[0]
        self.assertEqual(self.post(f'/api/admin/access/accounts/{uid}/delete',{'confirm':True}).status_code,200);self.assertNotIn(uid,[u['id'] for u in self.get('/api/admin/access').json['accounts']]);self.assertEqual(self.post('/api/admin/access/owners/2/offline-code',{'identity_checked':True}).status_code,200)
    def test_12_disable_reenable_and_self_protection(self):
        self.login();self.assertEqual(self.post('/api/admin/access/accounts/1/delete',{'confirm':True}).status_code,400);self.assertEqual(self.post('/api/admin/access/accounts/1/disable',{}).status_code,400)
        self.assertEqual(self.post('/api/admin/access/accounts/3/disable',{}).status_code,200);self.assertEqual(self.post('/api/admin/access/accounts/3/enable',{'identity_checked':True}).status_code,200)
        self.post('/api/admin/access/owners/1/revoke',{});self.assertEqual(self.post('/api/admin/access/accounts/3/enable',{'identity_checked':True}).status_code,400)
    def test_13_private_source_deletion_not_reimported(self):
        self.login();content=b'%PDF-1.4\nmanifest-test';sha=hashlib.sha256(content).hexdigest();stored=sha[:48]+'.pdf';path=Path(TMP.name)/'uploads'/stored;path.write_bytes(content);manifest=Path(TMP.name)/'private_documents.json';manifest.write_text(json.dumps([{'stored':stored,'sha256':sha,'name':'Private.pdf','year':2026,'unit_number':1,'category':'personal_plan'}]));self.addCleanup(lambda:manifest.unlink(missing_ok=True))
        d=self.get('/api/state').json['documents'][0];self.assertEqual(d['name'],'Private.pdf');self.assertEqual(self.upload(content).status_code,409)
        self.assertEqual(self.post(f'/api/documents/{d["id"]}/delete',{'confirm':True}).status_code,200);self.assertFalse(path.exists());self.assertFalse(self.get('/api/state').json['documents'])
    def test_14_no_code_in_audit_or_readable_database(self):
        r=self.make_offline()
        with db() as c:
            data=' '.join(str(tuple(x)) for x in c.execute('SELECT * FROM audit'))+' '.join(str(tuple(x)) for x in c.execute('SELECT * FROM offline_invites'))
        self.assertNotIn(r['code'],data);self.assertEqual(len(r['code']),32)
    def test_15_simultaneous_duplicate_only_one_is_stored(self):
        from concurrent.futures import ThreadPoolExecutor
        self.login();cookie=self.c.get_cookie('session',domain='localhost').value
        def upload_once(n):
            client=app.test_client();client.set_cookie('session',cookie)
            return client.post('/api/documents',data={'file':(io.BytesIO(b'%PDF-1.4\nsame-concurrent'),f'copy-{n}.pdf'),'audience':'all','privacy_checked':'on'},headers={'X-CSRF-Token':self.csrf},base_url='https://localhost').status_code
        with ThreadPoolExecutor(max_workers=2) as pool:codes=list(pool.map(upload_once,[1,2]))
        self.assertEqual(sorted(codes),[200,409])
        with db() as c:self.assertEqual(c.execute('select count(*) from documents').fetchone()[0],1)
    def test_16_delete_resets_invoice_review(self):
        self.login();self.upload();did=self.get('/api/state').json['documents'][0]['id']
        with db() as c:c.execute("INSERT INTO evidence_reviews VALUES('test-delete',?,100,'reviewed','Checked',?,1)",(did,now()))
        self.assertEqual(self.post(f'/api/documents/{did}/delete',{'confirm':True}).status_code,200)
        with db() as c:
            r=c.execute("SELECT * FROM evidence_reviews WHERE entry_key='test-delete'").fetchone();self.assertIsNone(r['document_id']);self.assertIsNone(r['invoice_cents']);self.assertEqual(r['status'],'missing');self.assertEqual(c.execute('SELECT count(*) FROM evidence_history').fetchone()[0],1)
    def test_17_disabling_offline_account_cancels_pending_reset(self):
        r=self.make_offline();self.assertEqual(self.activate(r).status_code,200)
        with db() as c:uid=c.execute('SELECT user_id FROM offline_owners WHERE owner_id=2').fetchone()[0]
        r=self.post('/api/admin/access/owners/2/offline-code',{'identity_checked':True}).json;self.post(f'/api/admin/access/accounts/{uid}/disable',{});self.assertEqual(self.activate(r).status_code,400)
if __name__=='__main__':unittest.main(verbosity=2)
