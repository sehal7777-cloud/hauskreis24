"""Isolierte Rechte- und Retrytests mit ausschliesslich synthetischen Nachrichten."""
import os,tempfile,unittest
TMP=tempfile.TemporaryDirectory();os.environ.update(DATA_DIR=TMP.name,APP_PREVIEW='1')
from app import app,db

class ConversationTest(unittest.TestCase):
    def setUp(self):
        self.c=app.test_client();self.token=self.c.get('/api/session').json['csrf'];self.role('admin')
        self.tid=self.post('/api/topics',{'title':'Synthetisches Thema','body':'Kein echter Inhalt'}).json['id']
    def post(self,url,data):return self.c.post(url,json=data,headers={'X-CSRF-Token':self.token})
    def role(self,role):
        self.post('/api/demo',{'role':role});self.token=self.c.get('/api/session').json['csrf']
    def reply(self,**kw):
        return self.post(f'/api/topics/{self.tid}/comments',{'body':'Synthetische Antwort','client_nonce':'synthetic_nonce_'+str(self.tid),**kw})
    def test_retry_same_message_exactly_once(self):
        a=self.reply();b=self.reply();self.assertEqual(a.status_code,200);self.assertEqual(a.json['id'],b.json['id']);self.assertTrue(b.json['duplicate'])
        self.assertEqual(len(self.c.get(f'/api/topics/{self.tid}').json['comments']),1)
    def test_nonce_conflict(self):
        self.reply();self.assertEqual(self.reply(body='Anderer Inhalt').status_code,409)
    def test_nonce_validation(self):
        for nonce in ['',True,[],1,'short','bad space'*4]:self.assertEqual(self.reply(client_nonce=nonce).status_code,400)
    def test_without_nonce_compatible(self):
        self.assertEqual(self.post(f'/api/topics/{self.tid}/comments',{'body':'Ohne Kennung'}).status_code,200)
    def test_member_cannot_delete_foreign_topic(self):
        self.role('member');self.assertEqual(self.post(f'/api/topics/{self.tid}/delete',{'confirm':True}).status_code,403)
    def test_owner_cannot_delete_topics_or_replies(self):
        self.role('member');tid=self.post('/api/topics',{'title':'Eigenes Thema','body':'Synthetisch'}).json['id'];self.tid=tid;self.reply()
        self.assertEqual(self.post(f'/api/topics/{tid}/delete',{'confirm':True}).status_code,403)
        self.assertEqual(self.c.get(f'/api/topics/{tid}').status_code,200)
        with db() as c:self.assertGreater(c.execute('SELECT count(*) FROM comments WHERE topic_id=?',(tid,)).fetchone()[0],0)
    def test_explicit_confirmation_and_csrf(self):
        for confirm in [None,False,'true',1]:self.assertEqual(self.post(f'/api/topics/{self.tid}/delete',{'confirm':confirm}).status_code,400)
        self.assertEqual(self.c.post(f'/api/topics/{self.tid}/delete',json={'confirm':True}).status_code,403)
    def test_admin_may_delete_others(self):
        self.role('member');tid=self.post('/api/topics',{'title':'Testthema','body':'Synthetisch'}).json['id'];self.role('admin')
        self.assertEqual(self.post(f'/api/topics/{tid}/delete',{'confirm':True}).status_code,200)
    def test_unknown_topic_and_empty_message(self):
        self.assertEqual(self.post('/api/topics/987654321/comments',{'body':'Test'}).status_code,404)
        self.assertEqual(self.reply(body='   ').status_code,400)
    def test_guest_blocked(self):
        guest=app.test_client();token=guest.get('/api/session').json['csrf']
        self.assertEqual(guest.get('/api/topics').status_code,401);self.assertEqual(guest.get(f'/api/topics/{self.tid}').status_code,401)
        self.assertEqual(guest.post(f'/api/topics/{self.tid}/delete',json={'confirm':True},headers={'X-CSRF-Token':token}).status_code,401)

if __name__=='__main__':unittest.main(verbosity=2)
