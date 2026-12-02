"""Synthetic admin CSV granting; no real contacts, accounts or provider calls."""
import io,time,unittest
from flask import Flask
from access_csv_module import install_access_csv
import test_secure_access as fixture
from test_secure_access import app,db,now
class CsvAccessTest(unittest.TestCase):
    get=fixture.SecureAccessTest.get;post=fixture.SecureAccessTest.post;start=fixture.SecureAccessTest.start;login=fixture.SecureAccessTest.login
    def setUp(self):
        with db() as c:
            for t in ['access_csv_previews','mail_book','limits','retired_owners']:c.execute('DELETE FROM '+t)
        fixture.SecureAccessTest.setUp(self);self.login()
        with db() as c:
            c.execute("UPDATE owners SET units='254/001',email='' WHERE id=1");c.execute("UPDATE owners SET units='254/002',email='' WHERE id=2");c.execute('UPDATE users SET approved=0 WHERE id=3');c.execute('DELETE FROM owner_access')
    def preview(self,text='email;units\nmember@example.test;254/001\ninvite@example.test;254/002\n'):
        return self.c.post('/api/admin/access/csv/preview',data={'file':(io.BytesIO(text.encode('utf-8-sig')),'SYNTHETIC.csv')},headers={'X-CSRF-Token':self.csrf},base_url='https://localhost')
    def commit(self,r,**extra):return self.post('/api/admin/access/csv/commit',dict(token=r.json['token'],identity_checked=True,confirm=True,**extra))
    def test_assign_authorize_enable_existing_without_creating_accounts_or_votes(self):
        r=self.preview();self.assertEqual(r.status_code,200,r.json);self.assertEqual(len(r.json['eligible']),2)
        with db() as c:self.assertEqual(c.execute('SELECT approved FROM users WHERE id=3').fetchone()[0],0)
        out=self.commit(r);self.assertEqual(out.status_code,200,out.json);self.assertEqual(out.json['authorized'],2);self.assertEqual(out.json['enabled'],1);self.assertEqual(out.json['registration_ready'],1)
        with db() as c:
            self.assertEqual(c.execute('SELECT count(*) FROM users').fetchone()[0],3);self.assertEqual(c.execute('SELECT count(*) FROM owner_access WHERE active=1').fetchone()[0],2);self.assertEqual(c.execute('SELECT approved,can_vote FROM users WHERE id=3').fetchone()[:],(1,0));self.assertEqual(c.execute('SELECT count(*) FROM mail_book').fetchone()[0],2)
        self.assertEqual(self.sent.__len__(),1) # Only the synthetic admin login OTP, never a batch mail.
    def test_single_use_expiry_encryption_and_required_confirmation(self):
        r=self.preview();token=r.json['token'];self.assertEqual(self.post('/api/admin/access/csv/commit',{'token':token,'confirm':True}).status_code,400)
        with db() as c:self.assertNotIn('member@example.test',c.execute('SELECT payload FROM access_csv_previews').fetchone()[0])
        self.assertEqual(self.commit(r).status_code,200);self.assertEqual(self.commit(r).status_code,409)
        r=self.preview()
        with db() as c:c.execute('UPDATE access_csv_previews SET expires=?',(time.time()-1,))
        self.assertEqual(self.commit(r).status_code,409)
    def test_name_mismatch_and_unknown_not_assigned(self):
        r=self.preview('email;units;label\nmember@example.test;254/001;WRONG PERSON\nunknown@example.test;254/999;Unknown\n');self.assertEqual(len(r.json['eligible']),0);self.assertEqual(len(r.json['skipped']),2);self.assertEqual(self.commit(r).status_code,400)
    def test_email_only_uses_existing_unique_assignment_and_comma_headers(self):
        r=self.preview('E-Mail\nmember@example.test\nunknown@example.test\n');self.assertEqual(len(r.json['eligible']),1);self.assertEqual(len(r.json['skipped']),1)
        r=self.preview('E-Mail,Einheiten\nmember@example.test,254/001\n');self.assertEqual(len(r.json['eligible']),1)
    def test_multiple_addresses_prefers_existing_login_else_skips_ambiguous(self):
        r=self.preview('email;units\nother@example.test;254/001\nmember@example.test;254/001\nx@example.test;254/002\ny@example.test;254/002\n');self.assertEqual(len(r.json['eligible']),1);self.assertEqual(r.json['eligible'][0]['email'],'member@example.test');self.assertEqual(len(r.json['skipped']),2)
    def test_duplicate_same_rows_are_one_party_and_shared_address_is_conflict(self):
        r=self.preview('email;units\nmember@example.test;254/001\nmember@example.test;254/001\n');self.assertEqual(len(r.json['eligible']),1)
        r=self.preview('email;units\nshared@example.test;254/001\nshared@example.test;254/002\n');self.assertEqual(len(r.json['eligible']),1) # First skipped due to existing different login, never granted twice.
        with db() as c:c.execute("UPDATE users SET owner_id=NULL WHERE id=3")
        r=self.preview('email;units\nshared@example.test;254/001\nshared@example.test;254/002\n');self.assertEqual(len(r.json['eligible']),0)
    def test_login_address_never_overwritten_or_role_escalated(self):
        r=self.preview('email;units\nnew@example.test;254/001\nmanagement@example.test;254/002\n');self.assertEqual(len(r.json['eligible']),0)
        with db() as c:self.assertEqual(c.execute('SELECT email,role FROM users WHERE id=3').fetchone()[:],('member@example.test','member'))
    def test_crossed_and_replacement_require_extra_batch_confirmation(self):
        with db() as c:c.execute("UPDATE owners SET email='old@example.test' WHERE id=2")
        r=self.preview('email;units;crossed\ninvite@example.test;254/002;ja\n');self.assertEqual(r.json['crossed'],1);self.assertEqual(r.json['replacements'],1);self.assertEqual(self.commit(r).status_code,400);self.assertEqual(self.commit(r,replace_existing=True).status_code,400);self.assertEqual(self.commit(r,replace_existing=True,include_crossed=True).status_code,200)
    def test_stale_preview_no_partial_writes(self):
        r=self.preview()
        with db() as c:c.execute("UPDATE owners SET label='SYNTHETIC changed' WHERE id=2")
        self.assertEqual(self.commit(r).status_code,409)
        with db() as c:self.assertEqual(c.execute('SELECT count(*) FROM owner_access').fetchone()[0],0);self.assertEqual(c.execute('SELECT approved FROM users WHERE id=3').fetchone()[0],0)
    def test_retired_deleted_offline_and_multiple_accounts_not_auto_restored(self):
        with db() as c:c.execute('INSERT INTO retired_owners VALUES(?,?,?)',(2,now(),1));c.execute('INSERT INTO account_deletions VALUES(?,?,?)',(3,now(),1))
        r=self.preview();self.assertEqual(len(r.json['eligible']),0)
    def test_offline_account_not_converted(self):
        with db() as c:c.execute('INSERT INTO offline_owners VALUES(?,?,?,1,?,?)',(1,'HK-SYNTHETIC',3,1,now()))
        r=self.preview();self.assertEqual(len(r.json['eligible']),1);self.assertIn('Einmalcode',r.json['skipped'][0]['reason'])
    def test_multiple_existing_accounts_and_management_invitation_skip(self):
        with db() as c:
            c.execute("UPDATE users SET owner_id=1 WHERE id=1");c.execute('INSERT INTO management_access VALUES(?,?,1,?,?,?)',('invite@example.test','SYNTHETIC',1,now(),time.time()+1000))
        r=self.preview();self.assertEqual(len(r.json['eligible']),0)
    def test_invalid_csv_control_chars_size_headers_and_empty(self):
        for text in ['', 'foo;units\nx;254/001\n','email;units\ninvalid;254/001\n','email;units\nx@example.test;254/001;extra\n','email;owner_id\nx@example.test;bad\n','email;units\n'+('x'*1000001)]:self.assertEqual(self.preview(text).status_code,400)
    def test_management_member_guests_and_csrf_denied(self):
        r=self.preview();self.assertEqual(self.c.post('/api/admin/access/csv/commit',json={'token':r.json['token']},base_url='https://localhost').status_code,403);self.assertEqual(self.get('/api/state',app.test_client()).status_code,401)
        self.login('management@example.test');self.assertEqual(self.preview().status_code,403)
        with db() as c:c.execute('UPDATE users SET approved=1 WHERE id=3');c.execute('INSERT INTO owner_access VALUES(?,?,1,?,?)',(1,'member@example.test',1,now()))
        self.login('member@example.test');self.assertEqual(self.preview().status_code,403)
        self.assertEqual(app.test_client().post('/api/admin/access/csv/preview',base_url='https://localhost').status_code,403)
    def test_multiple_member_accounts_same_party_not_granted(self):
        with db() as c:
            c.execute("INSERT INTO users(name,email,address,password,role,approved,owner_id,can_vote,created) SELECT 'SYNTHETIC second','second@example.test',address,password,'member',0,1,0,created FROM users WHERE id=3")
        r=self.preview();self.assertEqual(len(r.json['eligible']),1);self.assertIn('Mehrere Konten',r.json['skipped'][0]['reason'])
    def test_draft_bound_to_admin_and_deleted_with_account(self):
        r=self.preview()
        with db() as c:c.execute('UPDATE access_csv_previews SET user_id=2')
        self.assertEqual(self.commit(r).status_code,409)
        with db() as c:
            c.execute('UPDATE access_csv_previews SET user_id=1');c.execute('INSERT INTO account_deletions VALUES(?,?,?)',(1,now(),1));self.assertEqual(c.execute('SELECT count(*) FROM access_csv_previews').fetchone()[0],0)
    def test_case_duplicate_and_name_normalization_keep_one_owner(self):
        r=self.preview('email;units;label\nmember@example.test;254/001;Herr Testpartei 1\nMEMBER@example.test;254/001;Testpartei 1\n');self.assertEqual(len(r.json['eligible']),1);self.assertEqual(self.commit(r).status_code,200)
    def test_management_expiry_cannot_add_unseen_parties_at_commit(self):
        with db() as c:c.execute('INSERT INTO management_access VALUES(?,?,1,?,?,?)',('invite@example.test','SYNTHETIC',1,now(),time.time()+1000))
        r=self.preview();self.assertEqual(len(r.json['eligible']),1)
        from unittest.mock import patch
        with patch('access_csv_module.time.time',return_value=time.time()+1500):self.assertEqual(self.commit(r).status_code,409)
    def test_preview_mode_blocks_before_parsing(self):
        testapp=Flask('synthetic-csv-preview');testapp.secret_key='SYNTHETIC'
        install_access_csv(testapp,db,lambda *a:lambda fn:fn,lambda *a:None,now,True,lambda *a:None)
        for path in ['/api/admin/access/csv/preview','/api/admin/access/csv/commit']:self.assertEqual(testapp.test_client().post(path,json={}).status_code,403)
if __name__=='__main__':unittest.main(verbosity=2)
