"""Synthetic live-mode permission, migration, voice retry and calendar tests. No real mail."""
import io,json,unittest
from pathlib import Path
import test_secure_access as fixture
from test_secure_access import app,db,now
from werkzeug.security import generate_password_hash

class PremiumRefinementTest(unittest.TestCase):
    get=fixture.SecureAccessTest.get;post=fixture.SecureAccessTest.post;start=fixture.SecureAccessTest.start;login=fixture.SecureAccessTest.login
    def setUp(self):
        with db() as c:
            c.execute('DELETE FROM chat_audio');c.execute('DELETE FROM comments');c.execute('DELETE FROM topics');c.execute('DELETE FROM retired_owners');c.execute('DELETE FROM votes');c.execute('DELETE FROM polls');c.execute('DELETE FROM property_allocations');c.execute('DELETE FROM property_records')
        fixture.SecureAccessTest.setUp(self);self.login()
        self.tid=self.post('/api/topics',{'title':'SYNTHETIC topic','body':'SYNTHETIC body'}).json['id']
    def voice(self,content=None,nonce='synthetic_voice_nonce_001',tid=None,mime='audio/webm',csrf=None):
        return self.c.post(f'/api/topics/{tid or self.tid}/voice',data={'file':(io.BytesIO(content or b'\x1aE\xdf\xa3'+b'SYNTHETIC audio test header '*12),'synthetic.webm',mime),'client_nonce':nonce},headers={'X-CSRF-Token':csrf or self.csrf},base_url='https://localhost')
    def test_voice_saved_protected_playback(self):
        r=self.voice();self.assertEqual(r.status_code,200,r.json);cid=r.json['id'];audio=self.get(f'/api/comments/{cid}/audio');self.assertEqual(audio.status_code,200);self.assertEqual(audio.mimetype,'audio/webm');self.assertIn('no-store',audio.headers['Cache-Control']);self.assertEqual(self.get(f'/api/topics/{self.tid}').json['comments'][0]['has_audio'],1)
        guest=app.test_client();self.assertEqual(self.get(f'/api/comments/{cid}/audio',guest).status_code,401)
        self.login('management@example.test');self.assertEqual(self.get(f'/api/comments/{cid}/audio').status_code,403);self.assertEqual(self.voice().status_code,403)
    def test_voice_retry_and_conflicting_payload(self):
        a=self.voice();b=self.voice();self.assertEqual(a.json['id'],b.json['id']);self.assertTrue(b.json['duplicate']);self.assertEqual(self.voice(b'\x1aE\xdf\xa3'+b'X'*140).status_code,409)
        self.assertEqual(len(self.get(f'/api/topics/{self.tid}').json['comments']),1)
    def test_voice_rejects_unsafe_empty_oversize_nonce_csrf(self):
        self.assertEqual(self.voice(b'<html>'+b'X'*140).status_code,400);self.assertEqual(self.voice(b'\x1aE\xdf\xa3tiny').status_code,400);self.assertEqual(self.voice(mime='text/html').status_code,400);self.assertEqual(self.voice(nonce='bad').status_code,400);self.assertEqual(self.voice(csrf='wrong').status_code,403);self.assertEqual(self.voice(b'\x1aE\xdf\xa3'+b'x'*(8*1024*1024)).status_code,400);self.assertEqual(self.voice(tid=999999).status_code,404)
    def test_voice_deleted_only_with_admin_topic_removal(self):
        self.login('member@example.test');self.tid=self.post('/api/topics',{'title':'Own synthetic','body':'Own test'}).json['id'];cid=self.voice().json['id'];self.assertEqual(self.post(f'/api/topics/{self.tid}/delete',{'confirm':True}).status_code,403);self.login();self.assertEqual(self.post(f'/api/topics/{self.tid}/delete',{'confirm':True}).status_code,200);self.assertEqual(self.get(f'/api/comments/{cid}/audio').status_code,404)
        with db() as c:self.assertEqual(c.execute('SELECT count(*) FROM chat_audio').fetchone()[0],0)
    def test_bulk_existing_only_preserves_assignments_and_votes(self):
        with db() as c:
            c.execute('UPDATE users SET approved=0,can_vote=1 WHERE id=3');before=[tuple(r) for r in c.execute('SELECT id,email,owner_id,can_vote,password FROM users ORDER BY id')]
        p=self.get('/api/admin/access/accounts/bulk-enable');self.assertEqual([a['id'] for a in p.json['accounts']],[3]);self.assertEqual(self.post('/api/admin/access/accounts/bulk-enable',{'identity_checked':True}).status_code,400)
        r=self.post('/api/admin/access/accounts/bulk-enable',{'identity_checked':True,'confirm':True});self.assertEqual(r.json['enabled'],1)
        with db() as c:
            self.assertEqual([tuple(r) for r in c.execute('SELECT id,email,owner_id,can_vote,password FROM users ORDER BY id')],before);self.assertEqual(c.execute('SELECT count(*) FROM users').fetchone()[0],3)
    def test_bulk_skips_revoked_ambiguous_deleted_offline(self):
        with db() as c:c.execute('UPDATE owner_access SET active=0 WHERE owner_id=1');c.execute('UPDATE users SET approved=0 WHERE id=3')
        self.assertEqual(self.get('/api/admin/access/accounts/bulk-enable').json['accounts'],[])
        with db() as c:
            c.execute('UPDATE owner_access SET active=1 WHERE owner_id=1');c.execute("INSERT INTO users(name,email,address,password,role,approved,owner_id,created) VALUES('Second','second@example.test','Test',?,'member',0,1,?)",(generate_password_hash('Synthetic-password-1234'),now()))
        self.assertEqual(self.get('/api/admin/access/accounts/bulk-enable').json['accounts'],[])
    def test_member_and_management_cannot_change_central_data(self):
        for email in ['member@example.test','management@example.test']:
            self.login(email)
            for url in ['/api/admin/access/accounts/bulk-enable','/api/admin/owners/1/edit','/api/admin/owners/1/delete','/api/property/records/1/delete']:
                self.assertEqual(self.post(url,{'confirm':True,'identity_checked':True,'label':'FORGED'}).status_code,403,url)
            self.assertEqual(self.get('/api/admin/access/accounts/bulk-enable').status_code,403)
    def test_owner_edit_does_not_mutate_account_or_housing(self):
        with db() as c:before=[tuple(r) for r in c.execute('SELECT * FROM users')];units=[tuple(r) for r in c.execute('SELECT * FROM property_units')]
        self.assertEqual(self.post('/api/admin/owners/1/edit',{'label':'SYNTHETIC correction','address':'SYNTHETIC address','notes':'SYNTHETIC note','email':'forged@example.test','owner_id':2}).status_code,200)
        with db() as c:self.assertEqual([tuple(r) for r in c.execute('SELECT * FROM users')],before);self.assertEqual([tuple(r) for r in c.execute('SELECT * FROM property_units')],units);self.assertEqual(c.execute('SELECT email FROM owners WHERE id=1').fetchone()[0],'member@example.test')
    def test_owner_remove_keeps_references_blocks_reactivation_mail(self):
        self.assertEqual(self.post('/api/admin/owners/1/delete',{}).status_code,400)
        self.assertEqual(self.post('/api/admin/owners/1/delete',{'confirm':True}).status_code,200)
        self.assertNotIn(1,[o['id'] for o in self.get('/api/state').json['owners']]);self.assertNotIn(1,[o['id'] for o in self.get('/api/admin/access').json['owners']]);self.assertEqual(self.post('/api/admin/access/accounts/3/enable',{'identity_checked':True}).status_code,403)
        self.assertEqual(self.post('/api/admin/owners/1/edit',{'label':'NO'}).status_code,404)
        with db() as c:self.assertEqual(c.execute('SELECT owner_id FROM property_units WHERE id=1').fetchone()[0],1);self.assertEqual(c.execute('SELECT approved FROM users WHERE id=3').fetchone()[0],0);self.assertEqual(c.execute('SELECT email FROM owners WHERE id=1').fetchone()[0],'')
        r=self.post('/api/admin/mail/preview',{'all':True,'subject':'SYNTHETIC','body':'SYNTHETIC'});self.assertEqual(r.status_code,200,r.json);self.assertTrue(all(i['email']!='member@example.test' for i in r.json['items']))
    def test_official_calendar_all_nine_addresses_and_exports(self):
        r=self.get('/api/waste-calendar');self.assertEqual(r.status_code,200);data=r.json;self.assertEqual(len(data['schedules']),18);self.assertEqual(len(set(s['address'] for s in data['schedules'])),9)
        for s in data['schedules']:
            self.assertTrue(s['events']);self.assertTrue(all(e['date'].startswith(str(s['year'])) for e in s['events']));self.assertTrue(all('2026-12'<=e['date']<='2027-12-31' for e in s['events']))
        ex=self.get('/api/waste-calendar/export?address=Friedrichstr.+22');self.assertEqual(ex.status_code,200);self.assertIn(b'BEGIN:VCALENDAR',ex.data);self.assertIn(b'LOCATION:Friedrichstr. 22 Achim',ex.data);self.assertEqual(self.get('/api/waste-calendar/export?address=wrong').status_code,400)
        self.login('management@example.test');self.assertEqual(self.get('/api/waste-calendar').status_code,403)
    def test_waste_not_public(self):
        self.assertEqual(self.get('/api/waste-calendar',app.test_client()).status_code,401)
    def test_record_delete_success_and_allocation_guard(self):
        with db() as c:
            cur=c.execute("INSERT INTO property_records(title,category,status,record_date,created,updated,user_id,invoiced_cents) VALUES('SYNTHETIC','repair','planned','2026-12-01',?,?,1,10000)",(now(),now()));rid=cur.lastrowid
        self.assertEqual(self.post(f'/api/property/records/{rid}/delete',{'confirm':True}).status_code,200)
        with db() as c:
            cur=c.execute("INSERT INTO property_records(title,category,status,record_date,created,updated,user_id,invoiced_cents) VALUES('SYNTHETIC linked','repair','planned','2026-12-01',?,?,1,10000)",(now(),now()));rid=cur.lastrowid;c.execute("INSERT INTO property_allocations(record_id,unit_id,amount_cents,basis,reviewed,updated) VALUES(?,1,1000,'Synthetic evidence',1,?)",(rid,now()))
        self.assertEqual(self.post(f'/api/property/records/{rid}/delete',{'confirm':True}).status_code,409)
        with db() as c:self.assertIsNotNone(c.execute('SELECT id FROM property_records WHERE id=?',(rid,)).fetchone())
    def test_owner_admin_party_and_formal_procedure_guards(self):
        with db() as c:c.execute('UPDATE users SET owner_id=1 WHERE id=1')
        self.assertEqual(self.post('/api/admin/owners/1/delete',{'confirm':True}).status_code,400)
        with db() as c:c.execute('UPDATE users SET owner_id=NULL WHERE id=1')
        with db() as c:c.execute("INSERT INTO polls(title,body,kind,status,deadline,electorate,created,created_by) VALUES('SYNTHETIC','SYNTHETIC','formal','open','2099-01-01','[]',?,1)",(now(),));pid=c.execute('SELECT max(id) FROM polls').fetchone()[0]
        self.assertEqual(self.post('/api/admin/owners/1/delete',{'confirm':True}).status_code,409)
        with db() as c:c.execute('DELETE FROM polls WHERE id=?',(pid,))
    def test_voice_audio_survives_idempotent_reinstall(self):
        from premium_refinement import install_refinement
        r=self.voice();self.assertEqual(r.status_code,200)
        with db() as c:self.assertEqual(c.execute('SELECT count(*) FROM chat_audio').fetchone()[0],1)
        # CREATE IF NOT EXISTS does not replace tables or data.
        with db() as c:c.execute('CREATE TABLE IF NOT EXISTS chat_audio(comment_id INTEGER PRIMARY KEY,mime TEXT,content BLOB,sha256 TEXT)');self.assertEqual(c.execute('SELECT count(*) FROM chat_audio').fetchone()[0],1)
    def test_record_delete_confirmation_missing_reference(self):
        self.assertEqual(self.post('/api/property/records/987654/delete',{}).status_code,400);self.assertEqual(self.post('/api/property/records/987654/delete',{'confirm':True}).status_code,404)

if __name__=='__main__':unittest.main(verbosity=2)
