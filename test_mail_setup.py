"""Central admin setup. No real providers, credentials, network probes or mail."""
import io,json,os,unittest,subprocess,socket
from unittest.mock import patch,MagicMock
import test_portal_mail as fixtures
from test_secure_access import db,now
import personal_mail_transport as transport

class MailSetupTest(unittest.TestCase):
    setUp=fixtures.PortalMailTest.setUp;get=fixtures.PortalMailTest.get;post=fixtures.PortalMailTest.post;start=fixtures.PortalMailTest.start;login=fixtures.PortalMailTest.login;share=fixtures.PortalMailTest.share;import_rows=fixtures.PortalMailTest.import_rows;contacts=fixtures.PortalMailTest.contacts
    def test_01_admin_settings_fixed_modes_only(self):
        self.assertEqual(self.get('/api/mailbox').json['webde']['mode'],'ssl465')
        for mode in ['plain25','evil.example','',None]:self.assertEqual(self.post('/api/admin/mailbox/webde/settings',{'mode':mode}).status_code,400)
        self.assertEqual(self.post('/api/admin/mailbox/webde/settings',{'mode':'starttls587'}).status_code,200);self.assertEqual(self.get('/api/mailbox').json['webde']['mode'],'starttls587')
        self.assertEqual(self.c.post('/api/admin/mailbox/webde/settings',json={'mode':'ssl465'},base_url='https://localhost').status_code,403)
    def test_02_no_owner_management_or_guest_setup(self):
        for email in ['member@example.test','management@example.test']:
            self.login(email)
            for path in ['settings','probe']:self.assertEqual(self.post('/api/admin/mailbox/webde/'+path,{'mode':'ssl465'}).status_code,403)
        self.post('/api/logout',{});self.csrf=self.get('/api/session').json['csrf'];self.assertEqual(self.post('/api/admin/mailbox/webde/probe',{'mode':'ssl465'}).status_code,401)
    def test_03_probe_no_credentials_fixed_host_status_saved_admin_only(self):
        result=dict(status='network',mode='starttls587',host='smtp.web.de',port=587,message='SYNTHETIC network not reachable')
        with patch('personal_mail_transport.webde_probe',return_value=result) as probe,patch('personal_mail_transport.send') as send:
            r=self.post('/api/admin/mailbox/webde/probe',{'mode':'starttls587','host':'ignored.example'});self.assertEqual(r.status_code,200);probe.assert_called_once_with('starttls587');send.assert_not_called();self.assertEqual(self.get('/api/mailbox').json['webde']['last_check']['status'],'network')
        self.login('member@example.test');self.assertNotIn('last_check',self.get('/api/mailbox').json['webde'])
    def test_04_starttls_connect_persisted_for_send(self):
        self.post('/api/admin/mailbox/webde/settings',{'mode':'starttls587'});self.login('member@example.test')
        with patch('personal_mail_transport.webde_check') as check:
            r=self.post('/api/mailbox/webde',{'email':'synthetic@web.de','app_password':'SYNTHETIC-APP-PASSWORD','consent':True});self.assertEqual(r.status_code,200);check.assert_called_once_with('synthetic@web.de','SYNTHETIC-APP-PASSWORD','starttls587')
        r=self.c.post('/api/mailbox/preview',data={'subject':'SYNTHETIC','body':'SYNTHETIC','recipients':json.dumps(self.ids),'delivery_mode':'personal'},headers={'X-CSRF-Token':self.csrf},base_url='https://localhost');self.assertEqual(r.status_code,200)
        with patch('personal_mail_transport.send') as send:self.assertEqual(self.post('/api/mailbox/send/'+r.json['id'],{'confirm':True}).json['status'],'accepted');self.assertEqual(send.call_args.args[2]['smtp_mode'],'starttls587')
        state=self.get('/api/mailbox').json;self.assertNotIn('SYNTHETIC-APP-PASSWORD',json.dumps(state))
    def test_05_worker_starttls_probe_never_logs_in_or_sends(self):
        stdin=MagicMock();stdin.buffer.read.return_value=b'{"probe":true,"mode":"starttls587"}'
        with patch('sys.stdin',stdin),patch('sys.stdout',new_callable=io.StringIO) as out,patch('personal_mail_transport.smtplib.SMTP') as smtp:
            s=smtp.return_value.__enter__.return_value;s.ehlo.return_value=(250,b'SYNTHETIC');transport._webde_check_worker();self.assertEqual(out.getvalue(),'ok');self.assertEqual(smtp.call_args.args,('smtp.web.de',587));s.starttls.assert_called_once();s.login.assert_not_called();s.send_message.assert_not_called()
    def test_06_probe_deadline_dns_tls_and_stable_safe_status(self):
        with patch('subprocess.run',side_effect=subprocess.TimeoutExpired('SYNTHETIC',18)):self.assertEqual(transport.webde_probe('ssl465')['status'],'timeout')
        for code in [b'dns',b'tls',b'network',b'evil-secret']:
            with patch('subprocess.run',return_value=subprocess.CompletedProcess([],0,code)) as run:
                r=transport.webde_probe('starttls587');self.assertNotIn('evil-secret',json.dumps(r));self.assertEqual(run.call_args.kwargs['timeout'],18);self.assertEqual(json.loads(run.call_args.kwargs['input']),{'probe':True,'mode':'starttls587'})
        stdin=MagicMock();stdin.buffer.read.return_value=b'{"probe":true}'
        with patch('sys.stdin',stdin),patch('sys.stdout',new_callable=io.StringIO) as out,patch('personal_mail_transport.smtplib.SMTP_SSL',side_effect=socket.gaierror('SYNTHETIC')):transport._webde_check_worker();self.assertEqual(out.getvalue(),'dns')
    def test_07_starttls_send_requires_tls_and_keeps_bcc_envelope(self):
        payload=dict(subject='SYNTHETIC',body='SYNTHETIC',recipients=[{'email':'a@example.test'}],message_id='<synthetic@example.test>',attachments=[])
        with patch('personal_mail_transport.smtplib.SMTP') as cls:
            s=cls.return_value.__enter__.return_value;s.send_message.return_value={};transport.send('webde','synthetic@web.de',{'app_password':'SYNTHETIC','smtp_mode':'starttls587'},payload);self.assertEqual(cls.call_args.args,('smtp.web.de',587));s.starttls.assert_called_once();s.login.assert_called_once_with('synthetic@web.de','SYNTHETIC');self.assertEqual(s.send_message.call_args.kwargs['to_addrs'],['a@example.test'])
        with patch('personal_mail_transport.smtplib.SMTP') as cls:
            cls.return_value.__enter__.return_value.starttls.side_effect=RuntimeError('SYNTHETIC')
            with self.assertRaises(transport.SendUncertain):transport.send('webde','synthetic@web.de',{'app_password':'SYNTHETIC','smtp_mode':'starttls587'},payload)
            cls.return_value.__enter__.return_value.login.assert_not_called()
    def test_08_probe_rate_limit_and_recheck_admin_after_network(self):
        result=dict(status='ok',mode='ssl465',host='smtp.web.de',port=465,message='SYNTHETIC')
        def revoke(mode):
            with db() as c:c.execute('UPDATE users SET approved=0 WHERE id=1')
            return result
        with patch('personal_mail_transport.webde_probe',side_effect=revoke):self.assertEqual(self.post('/api/admin/mailbox/webde/probe',{'mode':'ssl465'}).status_code,403)
        with db() as c:self.assertIsNone(c.execute("SELECT value FROM mailbox_preferences WHERE key='webde_probe'").fetchone())

    def test_09_probe_rechecks_current_role_and_limits_requests(self):
        result=dict(status='ok',mode='ssl465',host='smtp.web.de',port=465,message='SYNTHETIC')
        def downgrade(mode):
            with db() as c:c.execute("UPDATE users SET role='owner' WHERE id=1")
            return result
        with patch('personal_mail_transport.webde_probe',side_effect=downgrade):self.assertEqual(self.post('/api/admin/mailbox/webde/probe',{'mode':'ssl465'}).status_code,403)
        with db() as c:
            self.assertIsNone(c.execute("SELECT value FROM mailbox_preferences WHERE key='webde_probe'").fetchone());c.execute("UPDATE users SET role='admin' WHERE id=1")
        with patch('personal_mail_transport.webde_probe',return_value=result) as probe:
            for _ in range(9):self.assertEqual(self.post('/api/admin/mailbox/webde/probe',{'mode':'ssl465'}).status_code,200)
            self.assertEqual(self.post('/api/admin/mailbox/webde/probe',{'mode':'ssl465'}).status_code,400);self.assertEqual(probe.call_count,9)

if __name__=='__main__':unittest.main(verbosity=2)
