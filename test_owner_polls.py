"""Simple owner-created non-binding polls. No legal vote rights are granted."""
import unittest,json
from datetime import datetime,timedelta,timezone
from werkzeug.security import generate_password_hash
import test_secure_access as fixture
from test_secure_access import app,db,now

class OwnerPollTest(unittest.TestCase):
    get=fixture.SecureAccessTest.get;post=fixture.SecureAccessTest.post;start=fixture.SecureAccessTest.start;login=fixture.SecureAccessTest.login
    def setUp(self):
        with db() as c:
            c.execute('DELETE FROM votes');c.execute('DELETE FROM polls');c.execute('DELETE FROM limits')
        fixture.SecureAccessTest.setUp(self)
        with db() as c:c.execute("INSERT INTO users(id,name,email,address,password,role,approved,owner_id,can_vote,created) VALUES(4,'Synthetic other owner','invite@example.test','Test',?,'member',1,2,0,?)",(generate_password_hash('Testpassword-1234'),now()))
        self.deadline=(datetime.now(timezone.utc)+timedelta(days=7)).isoformat()
    def create(self,**extra):
        return self.post('/api/polls',dict(title='SYNTHETIC gemeinsame Frage?',body='SYNTHETIC Beschreibung',kind='opinion',deadline=self.deadline,**extra))
    def poll(self,pid):return next(p for p in self.get('/api/state').json['polls'] if p['id']==pid)
    def test_01_every_owner_creates_without_formal_rights(self):
        self.login('member@example.test');r=self.create();self.assertEqual(r.status_code,200,r.json);p=self.poll(r.json['id']);self.assertEqual(p['eligible'],2);self.assertTrue(p['can_vote']);self.assertEqual(p['voting_mode'],'owners')
        with db() as c:self.assertEqual(c.execute('SELECT sum(verified) FROM owners').fetchone()[0],0);self.assertEqual(c.execute('SELECT sum(can_vote) FROM users').fetchone()[0],0)
    def test_02_all_approved_owner_parties_vote_once(self):
        self.login('member@example.test');pid=self.create().json['id'];self.assertEqual(self.post(f'/api/polls/{pid}/vote',{'choice':'yes','confirm':True}).status_code,200)
        self.assertEqual(self.post(f'/api/polls/{pid}/vote',{'choice':'no','confirm':True}).status_code,400)
        self.login('invite@example.test');self.assertEqual(self.post(f'/api/polls/{pid}/vote',{'choice':'no','confirm':True}).status_code,200);p=self.poll(pid);self.assertEqual((p['total'],p['counts']['yes'],p['counts']['no']),(2,1,1))
    def test_03_duplicate_account_does_not_add_party_or_second_vote(self):
        with db() as c:c.execute('UPDATE users SET owner_id=1 WHERE id=1')
        self.login('member@example.test');pid=self.create().json['id'];self.assertEqual(self.poll(pid)['eligible'],2);self.post(f'/api/polls/{pid}/vote',{'choice':'yes','confirm':True});self.login()
        self.assertEqual(self.post(f'/api/polls/{pid}/vote',{'choice':'no','confirm':True}).status_code,400)
    def test_04_member_cannot_bypass_formal_checks_with_forged_flags(self):
        self.login('member@example.test');j=dict(title='SYNTHETIC formal',body='Antrag',kind='formal',deadline=self.deadline,attest=True,register_note='checked',voting_mode='owners');self.assertEqual(self.post('/api/polls',j).status_code,400)
    def test_05_old_polls_preserve_verified_rules(self):
        with db() as c:
            owners=[dict(r) for r in c.execute('SELECT * FROM owners')];pid=c.execute("INSERT INTO polls(title,body,kind,deadline,created,created_by,electorate) VALUES('OLD','OLD','opinion',?,?,1,?)",(self.deadline,now(),json.dumps(owners))).lastrowid
        self.login('member@example.test');self.assertEqual(self.poll(pid)['voting_mode'],'verified');self.assertFalse(self.poll(pid)['can_vote']);self.assertEqual(self.post(f'/api/polls/{pid}/vote',{'choice':'yes','confirm':True}).status_code,400)
    def test_06_shared_content_rights_allow_owner_closure(self):
        self.login('member@example.test');pid=self.create().json['id'];self.login('invite@example.test');self.assertTrue(self.poll(pid)['can_close'])
        self.login('member@example.test');self.assertTrue(self.poll(pid)['can_close']);self.assertEqual(self.post(f'/api/polls/{pid}/close',{}).status_code,200);self.assertFalse(self.poll(pid)['can_vote'])
    def test_07_snapshot_excludes_unreleased_late_and_retired_parties(self):
        with db() as c:c.execute('UPDATE owner_access SET active=0 WHERE owner_id=2')
        self.login('member@example.test');pid=self.create().json['id'];self.assertEqual(self.poll(pid)['eligible'],1)
        with db() as c:c.execute('UPDATE owner_access SET active=1 WHERE owner_id=2')
        self.login('invite@example.test');self.assertFalse(self.poll(pid)['can_vote']);self.assertEqual(self.post(f'/api/polls/{pid}/vote',{'choice':'yes','confirm':True}).status_code,400)
    def test_08_management_guests_and_csrf_denied(self):
        self.assertEqual(self.create().status_code,401);self.login('management@example.test');self.assertEqual(self.create().status_code,403);self.login('member@example.test');self.assertEqual(self.c.post('/api/polls',json={},base_url='https://localhost').status_code,403)
    def test_09_optional_description_and_no_forged_mode(self):
        self.login('member@example.test');r=self.post('/api/polls',{'title':'Nur eine Frage?','kind':'opinion','deadline':self.deadline,'voting_mode':'verified','register_note':'SYNTHETIC should be ignored'});self.assertEqual(r.status_code,200,r.json);p=self.poll(r.json['id']);self.assertEqual(p['body'],'Nur eine Frage?');self.assertEqual(p['voting_mode'],'owners');self.assertEqual(p['register_note'],'')
    def test_10_no_empty_title_past_date_or_missing_confirmation(self):
        self.login('member@example.test')
        for title,deadline in [('',self.deadline),('Frage','2020-01-01T12:00:00+00:00'),('Frage','invalid')]:self.assertEqual(self.post('/api/polls',{'title':title,'kind':'opinion','deadline':deadline}).status_code,400)
        pid=self.create().json['id'];self.assertEqual(self.post(f'/api/polls/{pid}/vote',{'choice':'yes'}).status_code,400)
    def test_11_revoked_access_cannot_vote_and_report_remains_admin_only(self):
        self.login('member@example.test');pid=self.create().json['id'];self.assertEqual(self.get(f'/api/polls/{pid}/report').status_code,200)
        with db() as c:c.execute('UPDATE owner_access SET active=0 WHERE owner_id=1')
        self.assertEqual(self.post(f'/api/polls/{pid}/vote',{'choice':'yes','confirm':True}).status_code,401)
    def test_12_admin_formal_still_requires_verified_register(self):
        self.login();self.assertEqual(self.post('/api/polls',dict(title='Formal',body='Antrag',kind='formal',deadline=self.deadline,attest=True,register_note='Geprüft')).status_code,400)
    def test_13_admin_report_and_own_receipt_work_for_simple_mode(self):
        self.login('member@example.test');pid=self.create().json['id'];self.post(f'/api/polls/{pid}/vote',{'choice':'yes','confirm':True});r=self.get(f'/api/polls/{pid}/receipt');self.assertEqual(r.status_code,200);r.close();self.login();r=self.get(f'/api/polls/{pid}/report');self.assertEqual(r.status_code,200);self.assertTrue(r.data.startswith(b'%PDF'));r.close()

class AdminPollDeleteTest(unittest.TestCase):
    setUp=OwnerPollTest.setUp;get=OwnerPollTest.get;post=OwnerPollTest.post;start=OwnerPollTest.start;login=OwnerPollTest.login;create=OwnerPollTest.create
    def remove(self,pid,**kw):return self.post(f'/api/polls/{pid}/delete',dict(confirm=True,reason='SYNTHETIC versehentlich erstellt',**kw))
    def test_01_admin_removes_owner_poll_and_keeps_votes(self):
        self.login('member@example.test');pid=self.create().json['id'];self.post(f'/api/polls/{pid}/vote',{'choice':'yes','confirm':True})
        with db() as c:old=dict(c.execute('SELECT * FROM polls WHERE id=?',(pid,)).fetchone());votes=[dict(v) for v in c.execute('SELECT * FROM votes WHERE poll_id=?',(pid,))]
        self.login();self.assertEqual(self.remove(pid).status_code,200);self.assertEqual(self.get('/api/state').json['polls'],[])
        archive=self.get('/api/admin/polls/deleted').json['polls'];self.assertEqual(archive[0]['id'],pid)
        with db() as c:
            new=dict(c.execute('SELECT * FROM polls WHERE id=?',(pid,)).fetchone())
            for k in old:
                if k not in ['deleted_at','deleted_by','delete_reason']:self.assertEqual(new[k],old[k],k)
            self.assertEqual(new['deleted_by'],1);self.assertEqual(votes,[dict(v) for v in c.execute('SELECT * FROM votes WHERE poll_id=?',(pid,))]);self.assertEqual(c.execute("SELECT count(*) FROM audit WHERE action='poll_deleted'").fetchone()[0],1)
    def test_02_only_admin_can_delete_or_list_archive(self):
        self.login('member@example.test');pid=self.create().json['id'];self.assertEqual(self.remove(pid).status_code,403);self.assertEqual(self.get('/api/admin/polls/deleted').status_code,403)
        self.login('invite@example.test');self.assertEqual(self.remove(pid).status_code,403)
        self.login('management@example.test');self.assertEqual(self.remove(pid).status_code,403);self.assertEqual(self.get('/api/admin/polls/deleted').status_code,403)
        self.post('/api/logout',{});self.csrf=self.get('/api/session').json['csrf'];self.assertEqual(self.remove(pid).status_code,401)
    def test_03_strict_confirmation_and_reason_validation(self):
        self.login();pid=self.create().json['id']
        for j in [{},{'confirm':1,'reason':'SYNTHETIC reason'},{'confirm':'true','reason':'SYNTHETIC reason'},{'confirm':True,'reason':' '},{'confirm':True,'reason':42},{'confirm':True,'reason':'a'*1001},['not an object']]:
            self.assertEqual(self.post(f'/api/polls/{pid}/delete',j).status_code,400,j)
        self.assertEqual(len(self.get('/api/state').json['polls']),1)
    def test_04_deleted_poll_cannot_be_voted_closed_or_exported_by_member(self):
        self.login('member@example.test');pid=self.create().json['id'];self.post(f'/api/polls/{pid}/vote',{'choice':'yes','confirm':True});self.login();self.remove(pid);self.login('member@example.test')
        self.assertEqual(self.get('/api/state').json['polls'],[])
        for endpoint,j in [('vote',{'choice':'no','confirm':True}),('close',{})]:self.assertEqual(self.post(f'/api/polls/{pid}/{endpoint}',j).status_code,404)
        self.assertEqual(self.get(f'/api/polls/{pid}/report').status_code,404)
        r=self.get(f'/api/polls/{pid}/receipt');self.assertEqual(r.status_code,200);r.close()
        self.login('invite@example.test');self.assertEqual(self.get(f'/api/polls/{pid}/receipt').status_code,404)
    def test_05_idempotent_unknown_csrf_and_preview(self):
        from unittest.mock import patch
        self.login();pid=self.create().json['id'];self.assertEqual(self.c.post(f'/api/polls/{pid}/delete',json={'confirm':True,'reason':'SYNTHETIC reason'},base_url='https://localhost').status_code,403)
        with patch('app.PREVIEW',True):self.assertEqual(self.remove(pid).status_code,403)
        self.assertEqual(self.remove(pid).status_code,200);self.assertTrue(self.remove(pid).json['already_deleted']);self.assertEqual(self.remove(pid+10000).status_code,404)
        with db() as c:self.assertEqual(c.execute("SELECT count(*) FROM audit WHERE action='poll_deleted'").fetchone()[0],1)
    def test_06_formal_open_and_closed_can_be_removed_with_archive_warning(self):
        import io
        from pypdf import PdfReader
        self.login();pid=self.create().json['id']
        with db() as c:c.execute("UPDATE polls SET kind='formal' WHERE id=?",(pid,))
        self.assertEqual(self.remove(pid).status_code,200)
        r=self.get(f'/api/polls/{pid}/report');self.assertEqual(r.status_code,200);t=' '.join(p.extract_text() for p in PdfReader(io.BytesIO(r.data)).pages);r.close();self.assertIn('ADMINARCHIV',t);self.assertIn('SYNTHETIC versehentlich erstellt',t);self.assertIn('Historischer Stimmenstand',t)
        second=self.create().json['id'];self.post(f'/api/polls/{second}/close',{});self.assertEqual(self.remove(second).status_code,200)
    def test_07_migration_idempotent_and_new_poll_not_deleted(self):
        from app import init
        self.login();pid=self.create().json['id'];self.remove(pid);init();init();second=self.create().json['id'];self.assertNotEqual(pid,second);self.assertEqual([p['id'] for p in self.get('/api/state').json['polls']],[second]);self.assertEqual(len(self.get('/api/admin/polls/deleted').json['polls']),1)
    def test_08_deleted_formal_not_counted_as_running_and_metadata_safe(self):
        from app import poll_data
        self.login();pid=self.create().json['id']
        with db() as c:c.execute("UPDATE polls SET kind='formal' WHERE id=?",(pid,))
        self.remove(pid)
        with db() as c:
            self.assertIsNone(c.execute("SELECT id FROM polls WHERE kind='formal' AND status='open' AND deleted_at IS NULL").fetchone());p=c.execute('SELECT * FROM polls WHERE id=?',(pid,)).fetchone();u=c.execute('SELECT * FROM users WHERE id=1').fetchone();d=poll_data(c,p,u);self.assertFalse(d['can_vote']);self.assertFalse(d['can_close'])

if __name__=='__main__':unittest.main(verbosity=2)
