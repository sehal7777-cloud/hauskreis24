"""E-Mail-Tests ausschließlich gegen lokale Testdaten und simulierten SMTP-Transport."""
import os,tempfile,unittest,json,smtplib
from unittest.mock import patch
TMP=tempfile.TemporaryDirectory();os.environ['DATA_DIR']=TMP.name;os.environ['APP_PREVIEW']='0';os.environ['SECRET_KEY']='test-only-not-for-deployment-contacts-key'
from app import app,db,now
from test_support import isolate_legacy_auth
isolate_legacy_auth(app)
from werkzeug.security import generate_password_hash
from mail_worker import process_one,deliver
from contacts_module import normalize_rows,email_value

class ContactsTest(unittest.TestCase):
    def setUp(self):
        with db() as c:
            c.execute('DELETE FROM limits');c.execute('DELETE FROM mail_items');c.execute('DELETE FROM mail_batches');c.execute('DELETE FROM contact_imports');c.execute('DELETE FROM audit');c.execute('DELETE FROM users');c.execute('DELETE FROM owners')
            for i,role in [(1,'admin'),(2,'member')]:c.execute('INSERT INTO users(id,name,email,address,password,role,approved,created) VALUES(?,?,?,?,?,?,1,?)',(i,'Test '+role,role+'@example.test','Test',generate_password_hash('Testpassword-123'),role,now()))
            for i,em in [(1,'eins@example.test'),(2,'EINS@example.test'),(3,''),(4,'vier@example.test')]:c.execute('INSERT INTO owners(id,label,address,house,units,verified,email) VALUES(?,?,?,?,?,0,?)',(i,'Partei '+str(i),'Test','Dresdner Straße 2',str(i),em))
        self.c=app.test_client();self.c.environ_base['wsgi.url_scheme']='https';self.csrf=self.c.get('/api/session',base_url='https://localhost').json['csrf'];self.post('/api/login',{'email':'admin@example.test','password':'Testpassword-123'});self.csrf=self.c.get('/api/session',base_url='https://localhost').json['csrf']
    def post(self,url,j):return self.c.post(url,json=j,headers={'X-CSRF-Token':self.csrf},base_url='https://localhost')
    def draft(self,**kw):
        j={'all':True,'subject':'Hauskreis Test','body':'Lokaler Test, kein echter Versand.'};j.update(kw);r=self.post('/api/admin/mail/preview',j);self.assertEqual(r.status_code,200,r.json);return r.json
    def test_01_deduplicate_and_missing(self):
        d=self.draft();self.assertEqual(len(d['items']),2);self.assertEqual(len(d['missing']),1);self.assertEqual(d['duplicates_removed'],1)
        with db() as c:self.assertEqual(c.execute("SELECT count(*) FROM mail_items WHERE status!='draft'").fetchone()[0],0)
    def test_02_confirmation_and_idempotency(self):
        d=self.draft();url='/api/admin/mail/'+d['id']+'/send'
        with patch.dict(os.environ,{'SMTP_HOST':'mail.example.test','MAIL_FROM':'admin@example.test','SMTP_SEND_ENABLED':'1'}):
            self.assertEqual(self.post(url,{}).status_code,400);self.assertEqual(self.post(url,{'confirm':True}).status_code,200);self.assertEqual(self.post(url,{'confirm':True}).status_code,200)
        sent=[]
        while process_one(TMP.name+'/hauskreis.sqlite',send=lambda item:sent.append(item['email'])):pass
        self.assertEqual(len(sent),2);self.assertEqual(len(set(x.lower() for x in sent)),2)
    def test_03_mail_config_blocked(self):
        d=self.draft()
        with patch.dict(os.environ,{'SMTP_SEND_ENABLED':'0'}):self.assertEqual(self.post('/api/admin/mail/'+d['id']+'/send',{'confirm':True}).status_code,503)
    def test_04_import_two_phase_and_no_votes(self):
        data=[{'label':'Neue Partei','address':'','house':'Friedrichstraße 20','units':'254/001','email':'','notes':'Ungeprüft'}]
        r=self.post('/api/admin/contacts/import/preview',{'rows':data});self.assertEqual(r.status_code,200,r.json);token=r.json['token']
        with db() as c:self.assertEqual(c.execute('SELECT count(*) FROM owners').fetchone()[0],4)
        self.assertEqual(self.post('/api/admin/contacts/import/commit',{'token':token}).status_code,400)
        r=self.post('/api/admin/contacts/import/commit',{'token':token,'confirm':True});self.assertEqual(r.json['added'],1)
        with db() as c:
            self.assertEqual(c.execute("SELECT verified FROM owners WHERE label='Neue Partei'").fetchone()[0],0);self.assertEqual(c.execute('SELECT count(*) FROM users').fetchone()[0],2)
        r=self.post('/api/admin/contacts/import/preview',{'rows':data});r=self.post('/api/admin/contacts/import/commit',{'token':r.json['token'],'confirm':True});self.assertEqual(r.json['added'],0)
    def email_rows(self,email='new@example.test'):
        with db() as c:c.execute("UPDATE owners SET label='Partei 3',units='254/003',source_key='synthetic:003' WHERE id=3")
        return [{'label':'Partei 3','house':'Testhaus','units':'254/003','email':email,'source_key':'synthetic:003'}]
    def test_09_email_merge_contacts_only(self):
        data=self.email_rows();r=self.post('/api/admin/contacts/emails/preview',{'rows':data});self.assertEqual(r.status_code,200,r.json);self.assertEqual(len(r.json['changes']),1)
        with db() as c:
            before=[tuple(x) for x in c.execute('SELECT * FROM users')];self.assertEqual(c.execute('SELECT email FROM owners WHERE id=3').fetchone()[0],'')
        self.assertEqual(self.post('/api/admin/contacts/emails/commit',{'token':r.json['token']}).status_code,400)
        saved=self.post('/api/admin/contacts/emails/commit',{'token':r.json['token'],'confirm':True});self.assertEqual(saved.json['updated'],1)
        self.assertEqual(self.post('/api/admin/contacts/emails/commit',{'token':r.json['token'],'confirm':True}).status_code,409)
        with db() as c:
            self.assertEqual(c.execute('SELECT email FROM owners WHERE id=3').fetchone()[0],'new@example.test');self.assertEqual(before,[tuple(x) for x in c.execute('SELECT * FROM users')]);self.assertEqual(c.execute('SELECT count(*) FROM owner_access').fetchone()[0],0);self.assertEqual(c.execute('SELECT count(*) FROM mail_batches').fetchone()[0],0)
    def test_10_email_merge_blank_preserves(self):
        data=self.email_rows('')
        with db() as c:c.execute("UPDATE owners SET email='keep@example.test' WHERE id=3")
        r=self.post('/api/admin/contacts/emails/preview',{'rows':data});self.assertEqual(r.json['missing'],1);self.assertEqual(r.json['changes'],[])
        self.post('/api/admin/contacts/emails/commit',{'token':r.json['token'],'confirm':True})
        with db() as c:self.assertEqual(c.execute('SELECT email FROM owners WHERE id=3').fetchone()[0],'keep@example.test')
    def test_11_email_merge_conflict_and_stale(self):
        data=self.email_rows()
        with db() as c:c.execute("UPDATE owners SET email='old@example.test' WHERE id=3")
        r=self.post('/api/admin/contacts/emails/preview',{'rows':data});token=r.json['token'];self.assertEqual(r.json['replacements'],1)
        self.assertEqual(self.post('/api/admin/contacts/emails/commit',{'token':token,'confirm':True}).status_code,409)
        with db() as c:c.execute("UPDATE owners SET email='changed@example.test' WHERE id=3")
        self.assertEqual(self.post('/api/admin/contacts/emails/commit',{'token':token,'confirm':True,'replace_existing':True}).status_code,409)
        r=self.post('/api/admin/contacts/emails/preview',{'rows':data});self.assertEqual(self.post('/api/admin/contacts/emails/commit',{'token':r.json['token'],'confirm':True,'replace_existing':True}).status_code,200)
    def test_12_email_merge_exact_match_only(self):
        data=self.email_rows();data[0]['label']='Andere Partei'
        r=self.post('/api/admin/contacts/emails/preview',{'rows':data});self.assertEqual(len(r.json['unmatched']),1);self.assertEqual(r.json['changes'],[])
    def test_13_email_merge_nonadmin(self):
        self.post('/api/logout',{});self.csrf=self.c.get('/api/session',base_url='https://localhost').json['csrf'];self.post('/api/login',{'email':'member@example.test','password':'Testpassword-123'});self.csrf=self.c.get('/api/session',base_url='https://localhost').json['csrf']
        for path in ['preview','commit']:self.assertEqual(self.post('/api/admin/contacts/emails/'+path,{'rows':[],'confirm':True}).status_code,403)

    def test_05_validation_header_injection(self):
        for address in ['a@example.test\r\nBcc: other@example.test','a@example.test,b@example.test','not-an-address']:
            self.assertEqual(self.post('/api/admin/contacts/1',{'email':address}).status_code,400)
        self.assertEqual(self.post('/api/admin/mail/preview',{'all':True,'subject':'X\nBcc: x','body':'Test'}).status_code,400)
        self.assertEqual(self.post('/api/admin/mail/preview',{'owner_ids':[9999],'subject':'X','body':'Test'}).status_code,400)
    def test_06_non_admin_acl(self):
        self.post('/api/logout',{});self.csrf=self.c.get('/api/session',base_url='https://localhost').json['csrf'];self.post('/api/login',{'email':'member@example.test','password':'Testpassword-123'});self.csrf=self.c.get('/api/session',base_url='https://localhost').json['csrf']
        self.assertEqual(self.post('/api/admin/contacts/1',{'email':'a@example.test'}).status_code,403)
        self.assertEqual(self.post('/api/admin/mail/preview',{'all':True,'subject':'Test','body':'Test'}).status_code,403)
        s=self.c.get('/api/state',base_url='https://localhost').json;self.assertEqual(s['owners'],[]);self.assertNotIn('email',s['members'][0])
    def test_07_unknown_delivery_not_auto_retried(self):
        d=self.draft(owner_ids=[1],all=False)
        with db() as c:c.execute('UPDATE mail_batches SET confirmed=1 WHERE id=?',(d['id'],));c.execute("UPDATE mail_items SET status='queued' WHERE batch_id=?",(d['id'],))
        def fail(item):raise TimeoutError()
        self.assertTrue(process_one(TMP.name+'/hauskreis.sqlite',send=fail));self.assertFalse(process_one(TMP.name+'/hauskreis.sqlite',send=fail))
        with db() as c:self.assertEqual(c.execute('SELECT status FROM mail_items').fetchone()[0],'unknown')
    def test_08_private_single_recipient_smtp(self):
        class FakeSMTP:
            messages=[]
            def __init__(self,*a,**kw):pass
            def __enter__(self):return self
            def __exit__(self,*args):pass
            def ehlo(self):pass
            def starttls(self,**kw):pass
            def login(self,*a):pass
            def send_message(self,msg,**kw):self.messages.append((msg,kw));return {}
        with patch.dict(os.environ,{'SMTP_SEND_ENABLED':'1','SMTP_HOST':'mail.example.test','MAIL_FROM':'admin@example.test','SMTP_USER':'','SMTP_SECURITY':'starttls'}),patch('mail_worker.smtplib.SMTP',FakeSMTP):
            deliver({'email':'eins@example.test','subject':'Test','body':'Text','message_id':'<test@example.test>'})
        msg,args=FakeSMTP.messages[0];self.assertEqual(msg['To'],'eins@example.test');self.assertIsNone(msg['Cc']);self.assertIsNone(msg['Bcc']);self.assertEqual(args['to_addrs'],['eins@example.test'])

if __name__=='__main__':unittest.main(verbosity=2)
