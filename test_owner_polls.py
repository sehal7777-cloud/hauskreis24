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
    def test_04_member_cannot_create_formal_even_with_forged_flags(self):
        self.login('member@example.test');j=dict(title='SYNTHETIC formal',body='Antrag',kind='formal',deadline=self.deadline,attest=True,register_note='checked',voting_mode='owners');self.assertEqual(self.post('/api/polls',j).status_code,403)
    def test_05_old_polls_preserve_verified_rules(self):
        with db() as c:
            owners=[dict(r) for r in c.execute('SELECT * FROM owners')];pid=c.execute("INSERT INTO polls(title,body,kind,deadline,created,created_by,electorate) VALUES('OLD','OLD','opinion',?,?,1,?)",(self.deadline,now(),json.dumps(owners))).lastrowid
        self.login('member@example.test');self.assertEqual(self.poll(pid)['voting_mode'],'verified');self.assertFalse(self.poll(pid)['can_vote']);self.assertEqual(self.post(f'/api/polls/{pid}/vote',{'choice':'yes','confirm':True}).status_code,400)
    def test_06_creator_closes_only_own_simple_poll(self):
        self.login('member@example.test');pid=self.create().json['id'];self.login('invite@example.test');self.assertFalse(self.poll(pid)['can_close']);self.assertEqual(self.post(f'/api/polls/{pid}/close',{}).status_code,403)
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
        self.login('member@example.test');pid=self.create().json['id'];self.assertEqual(self.get(f'/api/polls/{pid}/report').status_code,403)
        with db() as c:c.execute('UPDATE owner_access SET active=0 WHERE owner_id=1')
        self.assertEqual(self.post(f'/api/polls/{pid}/vote',{'choice':'yes','confirm':True}).status_code,401)
    def test_12_admin_formal_still_requires_verified_register(self):
        self.login();self.assertEqual(self.post('/api/polls',dict(title='Formal',body='Antrag',kind='formal',deadline=self.deadline,attest=True,register_note='Geprüft')).status_code,400)
    def test_13_admin_report_and_own_receipt_work_for_simple_mode(self):
        self.login('member@example.test');pid=self.create().json['id'];self.post(f'/api/polls/{pid}/vote',{'choice':'yes','confirm':True});r=self.get(f'/api/polls/{pid}/receipt');self.assertEqual(r.status_code,200);r.close();self.login();r=self.get(f'/api/polls/{pid}/report');self.assertEqual(r.status_code,200);self.assertTrue(r.data.startswith(b'%PDF'));r.close()

if __name__=='__main__':unittest.main(verbosity=2)
