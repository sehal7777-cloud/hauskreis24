"""Portal shared-sender owner mail. Only mocked providers and synthetic recipients."""
import io,json,time,os,unittest,urllib.error
from unittest.mock import patch,MagicMock
import test_mailboxes as mailbox_fixture
from test_secure_access import app,db
import portal_mail_transport as portal

ENV={'APP_PREVIEW':'0','MAIL_PROVIDER':'resend','MAIL_FROM':'portal@example.test','RESEND_API_KEY':'SYNTHETIC-NOT-A-REAL-KEY','MAIL_SEND_ENABLED':'1','PORTAL_MAIL_ENABLED':'1'}
class PortalMailTest(unittest.TestCase):
    get=mailbox_fixture.MailboxesTest.get;post=mailbox_fixture.MailboxesTest.post;start=mailbox_fixture.MailboxesTest.start;login=mailbox_fixture.MailboxesTest.login
    share=mailbox_fixture.MailboxesTest.share;import_rows=mailbox_fixture.MailboxesTest.import_rows;contacts=mailbox_fixture.MailboxesTest.contacts
    def setUp(self):
        self.env=patch.dict(os.environ,ENV);self.env.start();self.addCleanup(self.env.stop)
        mailbox_fixture.MailboxesTest.setUp(self)
        with db() as c:c.execute('DELETE FROM portal_mail_submissions')
        self.ids=self.contacts();self.login('member@example.test')
    def preview(self,**kw):
        data=dict(subject='SYNTHETIC subject',body='SYNTHETIC body',recipients=json.dumps(self.ids),delivery_mode='portal');data.update(kw)
        return self.c.post('/api/mailbox/preview',data=data,headers={'X-CSRF-Token':self.csrf},base_url='https://localhost')
    def accepted(self,p):return dict(status='accepted',accepted=len(p['recipients']),rejected=0,unknown=0,total=len(p['recipients']))
    def test_01_owner_without_mailbox_preview_explicit_send_idempotent(self):
        state=self.get('/api/mailbox').json;self.assertTrue(state['portal']['ready']);self.assertIsNone(state['mailbox']);r=self.preview();self.assertEqual(r.status_code,200,r.json);token=r.json['id'];self.assertEqual(r.json['reply_to'],'member@example.test');self.assertEqual(r.json['from_email'],'portal@example.test');self.assertIn('Eigentümernachricht',r.json['subject'])
        with patch('portal_mail_transport.send',side_effect=self.accepted) as sender:
            self.assertEqual(self.post('/api/mailbox/send/'+token,{'confirm':'true'}).status_code,400);sender.assert_not_called()
            result=self.post('/api/mailbox/send/'+token,{'confirm':True});self.assertEqual(result.json['status'],'accepted');self.assertEqual(self.post('/api/mailbox/send/'+token,{'confirm':True}).json['accepted'],2);sender.assert_called_once()
        with db() as c:self.assertEqual(c.execute('SELECT payload FROM mailbox_previews WHERE id=?',(token,)).fetchone()[0],'')
    def test_02_only_self_can_confirm_and_no_management_or_guest(self):
        token=self.preview().json['id'];self.login();self.assertEqual(self.post('/api/mailbox/send/'+token,{'confirm':True}).status_code,404)
        self.login('management@example.test');self.assertEqual(self.preview().status_code,403);self.assertEqual(self.get('/api/mailbox').status_code,403)
        self.post('/api/logout',{});self.csrf=self.get('/api/session').json['csrf'];self.assertEqual(self.preview().status_code,401)
    def test_03_disabled_unconfigured_and_preview_blocked(self):
        with patch.dict(os.environ,{'PORTAL_MAIL_ENABLED':'0'}):self.assertFalse(self.get('/api/mailbox').json['portal']['ready']);self.assertEqual(self.preview().status_code,409)
        with patch.dict(os.environ,{'MAIL_SEND_ENABLED':'0'}):self.assertEqual(self.preview().status_code,409)
        with patch.dict(os.environ,{'APP_PREVIEW':'1'}):self.assertEqual(self.preview().status_code,409)
    def test_04_recipient_changes_and_expiry_fail_before_send(self):
        token=self.preview().json['id']
        with db() as c:c.execute('UPDATE mail_book SET email=? WHERE id=?',('changed@example.test',self.ids[0]))
        with patch('portal_mail_transport.send') as sender:self.assertEqual(self.post('/api/mailbox/send/'+token,{'confirm':True}).status_code,409);sender.assert_not_called()
        token=self.preview().json['id']
        with db() as c:c.execute('UPDATE mailbox_previews SET expires=? WHERE id=?',(time.time()-1,token))
        self.assertEqual(self.post('/api/mailbox/send/'+token,{'confirm':True}).status_code,400)
    def test_05_configuration_and_revoked_access_fail(self):
        token=self.preview().json['id']
        with patch.dict(os.environ,{'MAIL_FROM':'other@example.test'}):self.assertEqual(self.post('/api/mailbox/send/'+token,{'confirm':True}).status_code,409)
        with db() as c:c.execute('UPDATE owner_access SET active=0 WHERE owner_id=1')
        self.assertEqual(self.post('/api/mailbox/send/'+token,{'confirm':True}).status_code,401)
    def test_06_only_published_ids_no_arbitrary_addresses_or_mode(self):
        self.assertEqual(self.preview(recipients=json.dumps(['attacker@example.test'])).status_code,400);self.assertEqual(self.preview(recipients=json.dumps([999999])).status_code,400);self.assertEqual(self.preview(delivery_mode='forged').status_code,400);self.assertEqual(self.preview(subject='HEADER\nInjection').status_code,400)
        with db() as c:c.execute('UPDATE mail_book SET published=0 WHERE id=?',(self.ids[0],))
        self.assertEqual(self.preview().status_code,400)
    def test_07_unknown_partial_rejected_never_retry(self):
        for status in ['unknown','partial','rejected']:
            token=self.preview().json['id'];result=dict(status=status,accepted=1 if status=='partial' else 0,rejected=2 if status=='rejected' else 0,unknown=1 if status=='partial' else 0 if status=='rejected' else 2,total=2)
            with patch('portal_mail_transport.send',return_value=result) as send:
                self.assertEqual(self.post('/api/mailbox/send/'+token,{'confirm':True}).json['status'],status);self.assertEqual(self.post('/api/mailbox/send/'+token,{'confirm':True}).json['status'],status);send.assert_called_once()
    def test_08_user_rate_limit_reserves_attempts_atomically(self):
        with patch('portal_mail_transport.send',side_effect=self.accepted):
            for _ in range(5):self.assertEqual(self.post('/api/mailbox/send/'+self.preview().json['id'],{'confirm':True}).status_code,200)
            token=self.preview().json['id'];self.assertEqual(self.post('/api/mailbox/send/'+token,{'confirm':True}).status_code,429)
        with db() as c:self.assertEqual(c.execute('SELECT count(*) FROM portal_mail_submissions').fetchone()[0],5)
    def test_09_global_quota_counts_other_senders(self):
        with db() as c:
            for i in range(30):c.execute('INSERT INTO portal_mail_submissions VALUES(?,1,?,1,?,?)',('SYNTHETIC'+str(i),'accepted','{}',time.time()))
        with patch('portal_mail_transport.send') as send:self.assertEqual(self.post('/api/mailbox/send/'+self.preview().json['id'],{'confirm':True}).status_code,429);send.assert_not_called()
    def test_10_attachments_encrypted_and_no_send_before_confirm(self):
        with patch('portal_mail_transport.send',side_effect=self.accepted) as sender:
            r=self.preview(files=(io.BytesIO(b'%PDF-1.4 SYNTHETIC'),'synthetic.pdf'));self.assertEqual(r.status_code,200);sender.assert_not_called();token=r.json['id']
            with db() as c:self.assertNotIn('SYNTHETIC',c.execute('SELECT payload FROM mailbox_previews WHERE id=?',(token,)).fetchone()[0])
            self.post('/api/mailbox/send/'+token,{'confirm':True});self.assertEqual(sender.call_args.args[0]['attachments'][0]['name'],'synthetic.pdf')
        self.assertEqual(self.preview(files=(io.BytesIO(b'not a pdf'),'bad.pdf')).status_code,400)
    def test_11_no_forced_personal_connection_and_csrf_required(self):
        self.assertEqual(self.preview(delivery_mode='personal').status_code,409);token=self.preview().json['id'];self.assertEqual(self.c.post('/api/mailbox/send/'+token,json={'confirm':True},base_url='https://localhost').status_code,403)
        with patch('portal_mail_transport.send',side_effect=TimeoutError('SYNTHETIC SECRET')):r=self.post('/api/mailbox/send/'+token,{'confirm':True});self.assertEqual(r.json['status'],'unknown');self.assertNotIn('SECRET',r.get_data(as_text=True))
    def test_12_confirm_rechecks_authorization_and_dedupes(self):
        self.ids=self.ids*2;r=self.preview();self.assertEqual(len(r.json['recipients']),2)
        token=r.json['id']
        with db() as c:c.execute('UPDATE users SET approved=0 WHERE id=3')
        self.assertIn(self.post('/api/mailbox/send/'+token,{'confirm':True}).status_code,[401,403])

    def test_13_offline_account_has_no_personal_reply_address(self):
        from test_secure_access import now
        with db() as c:c.execute("INSERT INTO offline_owners VALUES(1,'HK-SYNTHETIC',3,1,1,?)",(now(),))
        r=self.preview();self.assertEqual(r.status_code,200);self.assertEqual(r.json['reply_to'],'');self.assertIn('Antworten gehen an die Portaladresse',r.json['body'])
    def test_14_daily_recipient_budget_and_admin_same_limits(self):
        with db() as c:c.execute('INSERT INTO portal_mail_submissions VALUES(?,1,?,2999,?,?)',('SYNTHETIC-LARGE','accepted','{}',time.time()-7200))
        self.login();r=self.preview();self.assertEqual(r.status_code,200)
        with patch('portal_mail_transport.send') as send:self.assertEqual(self.post('/api/mailbox/send/'+r.json['id'],{'confirm':True}).status_code,429);send.assert_not_called()

class PortalTransportTest(unittest.TestCase):
    def setUp(self):self.env=patch.dict(os.environ,ENV);self.env.start();self.addCleanup(self.env.stop)
    def payload(self,n=2):return dict(subject='SYNTHETIC Subject',body='SYNTHETIC Text',reply_to='member@example.test',message_id='<SYNTHETIC@example.test>',attachments=[dict(name='file.txt',mime='text/plain',content='U1lOVEhFVElD')],recipients=[dict(email=f'synthetic-{i}@example.test') for i in range(n)])
    def opener(self):
        opener=MagicMock();response=opener.open.return_value.__enter__.return_value;response.status=200;response.read.return_value=b'{"id":"SYNTHETIC-ID"}';return opener
    def test_01_resend_bcc_sender_reply_attachments_and_100_recipients(self):
        opener=self.opener()
        with patch('portal_mail_transport.urllib.request.build_opener',return_value=opener):result=portal.send(self.payload(100))
        self.assertEqual(result['accepted'],100);self.assertEqual(opener.open.call_count,3)
        keys=[]
        for call in opener.open.call_args_list:
            req=call.args[0];j=json.loads(req.data);self.assertEqual(j['to'],['portal@example.test']);self.assertEqual(j['reply_to'],'member@example.test');self.assertEqual(j['from'],'portal@example.test');self.assertLessEqual(len(j['bcc']),49);self.assertEqual(j['attachments'][0]['content'],'U1lOVEhFVElD');self.assertNotIn('cc',j);keys.append(req.get_header('Idempotency-key'))
        self.assertEqual(len(set(keys)),3)
    def test_02_partial_resend_stops_and_no_secret_error(self):
        opener=self.opener();good=opener.open.return_value;opener.open.side_effect=[good,urllib.error.HTTPError('https://api.resend.com/emails',429,'SYNTHETIC',{},None)]
        with patch('portal_mail_transport.urllib.request.build_opener',return_value=opener):r=portal.send(self.payload(100))
        self.assertEqual((r['status'],r['accepted'],r['rejected'],r['unknown']),('partial',49,49,2));self.assertEqual(opener.open.call_count,2)
    def test_03_smtp_tls_hidden_envelope_and_reply_to(self):
        with patch.dict(os.environ,{'MAIL_PROVIDER':'smtp','SMTP_HOST':'smtp.example.test','SMTP_PORT':'587','SMTP_SECURITY':'starttls','SMTP_SEND_ENABLED':'1'}),patch('portal_mail_transport.smtplib.SMTP') as cls:
            smtp=cls.return_value.__enter__.return_value;smtp.send_message.return_value={};r=portal.send(self.payload());self.assertEqual(r['status'],'accepted');smtp.starttls.assert_called_once();msg=smtp.send_message.call_args.args[0];self.assertIsNone(msg['Bcc']);self.assertEqual(msg['To'],'portal@example.test');self.assertEqual(msg['Reply-To'],'member@example.test');self.assertIn('synthetic-0@example.test',smtp.send_message.call_args.kwargs['to_addrs'])
    def test_04_provider_reject_timeout_bad_headers_and_kill_switch(self):
        opener=self.opener();opener.open.side_effect=TimeoutError()
        with patch('portal_mail_transport.urllib.request.build_opener',return_value=opener):self.assertEqual(portal.send(self.payload())['status'],'unknown');self.assertEqual(opener.open.call_count,1)
        with patch.dict(os.environ,{'PORTAL_MAIL_ENABLED':'0'}):self.assertFalse(portal.configuration()['ready'])
        bad=self.payload();bad['subject']='Header\nattack'
        with self.assertRaises(ValueError):portal.send(bad)

if __name__=='__main__':unittest.main(verbosity=2)
