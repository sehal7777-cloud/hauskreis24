"""Synthetic persisted unread notification regression; no real accounts or messages."""
import unittest
import test_secure_access as fixture
from test_secure_access import app,db,now
class HeaderTest(unittest.TestCase):
    get=fixture.SecureAccessTest.get;post=fixture.SecureAccessTest.post;start=fixture.SecureAccessTest.start;login=fixture.SecureAccessTest.login
    def setUp(self):
        with db() as c:
            c.execute('DELETE FROM comments');c.execute('DELETE FROM topics');c.execute('DELETE FROM chat_notice_reads');c.execute('DELETE FROM limits')
        fixture.SecureAccessTest.setUp(self);self.login()
    def topic(self):return self.post('/api/topics',{'title':'SYNTHETIC Thema','body':'SYNTHETIC Start'}).json['id']
    def unread(self):return self.get('/api/chat/unread').json['unread']
    def read(self,tid):
        data=self.get('/api/topics/'+str(tid)).json
        return self.post('/api/topics/'+str(tid)+'/read',{'cursor':data['read_cursor']})
    def test_own_messages_not_counted_and_other_messages_counted(self):
        tid=self.topic();self.assertEqual(self.unread(),0);self.login('member@example.test');self.assertEqual(self.unread(),1)
        self.post(f'/api/topics/{tid}/comments',{'body':'SYNTHETIC eigene Antwort'});self.assertEqual(self.unread(),1)
        self.login();self.assertEqual(self.unread(),1)
    def test_open_fetch_does_not_mark_read_and_read_is_per_user(self):
        tid=self.topic();self.login('member@example.test');self.get('/api/topics/'+str(tid));self.assertEqual(self.unread(),1);self.assertEqual(self.read(tid).status_code,200);self.assertEqual(self.unread(),0)
        self.login();self.post(f'/api/topics/{tid}/comments',{'body':'SYNTHETIC neu'});self.login('member@example.test');self.assertEqual(self.unread(),1)
    def test_snapshot_does_not_swallow_later_message_and_read_is_monotonic(self):
        tid=self.topic();self.login('member@example.test');old=self.get(f'/api/topics/{tid}').json['read_cursor'];self.login();self.post(f'/api/topics/{tid}/comments',{'body':'SYNTHETIC nach Snapshot'});self.login('member@example.test')
        self.post(f'/api/topics/{tid}/read',{'cursor':old});self.assertEqual(self.unread(),1);self.read(tid);self.post(f'/api/topics/{tid}/read',{'cursor':old});self.assertEqual(self.unread(),0)
    def test_read_one_topic_leaves_other_unread(self):
        a=self.topic();b=self.topic();self.login('member@example.test');self.read(a);self.assertEqual(self.unread(),1);self.assertEqual(self.get('/api/chat/unread').json['topics'][0]['topic_id'],b)
    def test_delete_removes_counts_and_reused_topic_id_still_unread(self):
        tid=self.topic();self.login('member@example.test');self.read(tid);self.login();self.post(f'/api/topics/{tid}/delete',{});new=self.topic();self.login('member@example.test');self.assertEqual(self.unread(),1);self.assertEqual(self.read(new).status_code,200);self.assertEqual(self.unread(),0)
    def test_guests_management_and_csrf_blocked(self):
        tid=self.topic();self.assertEqual(self.get('/api/chat/unread',app.test_client()).status_code,401)
        self.assertEqual(self.c.post(f'/api/topics/{tid}/read',json={'cursor':0},base_url='https://localhost').status_code,403)
        self.login('management@example.test');self.assertEqual(self.get('/api/chat/unread').status_code,403);self.assertEqual(self.post(f'/api/topics/{tid}/read',{'cursor':0}).status_code,403)
    def test_invalid_future_cursor_and_missing_topic_rejected(self):
        tid=self.topic()
        for cursor in [-1,True,'1',None,999999999]:self.assertEqual(self.post(f'/api/topics/{tid}/read',{'cursor':cursor}).status_code,400)
        self.assertEqual(self.post('/api/topics/999999/read',{'cursor':0}).status_code,404)
    def test_read_survives_new_login(self):
        tid=self.topic();self.login('member@example.test');self.read(tid);self.login();self.login('member@example.test');self.assertEqual(self.unread(),0)
if __name__=='__main__':unittest.main(verbosity=2)
