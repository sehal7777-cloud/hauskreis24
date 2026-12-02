"""Mail-Transport nur mit HTTPS-/SMTP-Mocks. Keine Netzaufrufe oder echten API-Keys."""
import io,json,os,unittest,urllib.error
from unittest.mock import patch,MagicMock
import mail_transport as mail

class MailTransportTest(unittest.TestCase):
    def setUp(self):
        self.env=patch.dict(os.environ,{'APP_PREVIEW':'0','MAIL_PROVIDER':'resend','RESEND_API_KEY':'synthetic-test-key','MAIL_SEND_ENABLED':'1','MAIL_FROM':'zugang@example.test','SMTP_SEND_ENABLED':'0'},clear=True);self.env.start();self.addCleanup(self.env.stop)
        self.response=MagicMock();self.response.status=200;self.response.read.return_value=b'{"id":"synthetic-provider-id"}'
        self.response.__enter__.return_value=self.response
        self.opener=MagicMock();self.opener.open.return_value=self.response
        self.network=patch('mail_transport.urllib.request.build_opener',return_value=self.opener);self.network.start();self.addCleanup(self.network.stop)
    def send(self,**kw):return mail.send_text('owner@example.test','Testbetreff','Test ohne echte Daten',**kw)
    def request(self):return self.opener.open.call_args.args[0]
    def test_01_resend_request_https_single_recipient(self):
        self.assertTrue(mail.mail_ready());self.send();req=self.request();self.assertEqual(req.full_url,'https://api.resend.com/emails');self.assertEqual(req.method,'POST');data=json.loads(req.data);self.assertEqual(data['to'],['owner@example.test']);self.assertNotIn('cc',data);self.assertNotIn('bcc',data);self.assertNotIn('attachments',data);self.assertEqual(req.get_header('Authorization'),'Bearer synthetic-test-key');self.assertEqual(self.opener.open.call_args.kwargs['timeout'],15)
    def test_02_switch_preview_and_unknown_provider_fail_closed(self):
        for key,value in [('MAIL_SEND_ENABLED','0'),('RESEND_API_KEY',''),('APP_PREVIEW','1'),('MAIL_PROVIDER','unknown')]:
            with self.subTest(key=key),patch.dict(os.environ,{key:value}):
                self.assertFalse(mail.mail_ready())
                with self.assertRaises(mail.MailConfigurationError):self.send()
        self.opener.open.assert_not_called()
    def test_03_header_injection_blocked(self):
        for key,value in [('MAIL_FROM','sender@example.test\r\nBcc: other@example.test')]:
            with patch.dict(os.environ,{key:value}):
                with self.assertRaises(ValueError):self.send()
        for address,subject in [('owner@example.test\nBcc: other@example.test','Test'),('owner@example.test','X\nBcc: other@example.test')]:
            with self.assertRaises(ValueError):mail.send_text(address,subject,'Test')
        self.opener.open.assert_not_called()
    def test_04_no_smtp_fallback_or_retry(self):
        self.opener.open.side_effect=TimeoutError('sensitive-password-code')
        with patch('mail_transport.smtplib.SMTP') as smtp:
            with self.assertRaises(mail.MailUncertainError) as e:self.send()
            self.assertNotIn('sensitive',str(e.exception));self.assertEqual(self.opener.open.call_count,1);smtp.assert_not_called()
    def test_05_http_rejection_sanitized(self):
        for code in [401,403,422,429]:
            self.opener.open.side_effect=urllib.error.HTTPError('https://api.resend.com/emails',code,'sensitive-body',{},io.BytesIO(b'private-code-and-api-key'))
            with self.assertRaises(mail.MailRejectedError) as e:self.send()
            self.assertNotIn('private',str(e.exception));self.assertIn(str(code),str(e.exception))
    def test_06_server_failure_uncertain(self):
        self.opener.open.side_effect=urllib.error.HTTPError('https://api.resend.com/emails',503,'private',{},io.BytesIO(b'private'))
        with self.assertRaises(mail.MailUncertainError):self.send()
    def test_07_bad_success_body_not_assumed_delivered(self):
        for raw in [b'{}',b'not-json',b'{"id":null}',b'x'*65537]:
            self.response.read.return_value=raw
            with self.assertRaises(mail.MailUncertainError):self.send()
    def test_08_worker_idempotency_stable(self):
        self.send(message_id='<synthetic-job@example.test>');first=self.request().get_header('Idempotency-key');self.send(message_id='<synthetic-job@example.test>');self.assertEqual(first,self.request().get_header('Idempotency-key'));self.assertEqual(json.loads(self.request().data)['headers']['Message-ID'],'<synthetic-job@example.test>')
    def test_09_separate_security_sends_different_keys(self):
        self.send();first=self.request().get_header('Idempotency-key');self.send();self.assertNotEqual(first,self.request().get_header('Idempotency-key'))
    def test_10_redirect_never_forward_credentials(self):
        with self.assertRaises(mail.MailRejectedError):mail._NoRedirect().redirect_request(None,None,302,'redirect',{},'https://other.invalid/')
    def test_11_smtp_compatibility_and_explicit_permission(self):
        with patch.dict(os.environ,{'MAIL_PROVIDER':'smtp','SMTP_HOST':'smtp.example.test','SMTP_SEND_ENABLED':'1','SMTP_PORT':'587','SMTP_SECURITY':'starttls'}),patch('mail_transport.smtplib.SMTP') as mock:
            mock.return_value.__enter__.return_value.send_message.return_value={};self.assertTrue(mail.mail_ready());self.send();client=mock.return_value.__enter__.return_value;client.starttls.assert_called_once();msg=client.send_message.call_args.args[0];self.assertEqual(msg['To'],'owner@example.test');self.assertIsNone(msg['Cc']);self.assertIsNone(msg['Bcc'])
        self.opener.open.assert_not_called()
    def test_12_security_wrapper_uses_https(self):
        from secure_access import send_security_mail
        send_security_mail('owner@example.test','Sicherheits-Test','Nur synthetischer Text');self.opener.open.assert_called_once()
    def test_13_ready_not_equal_network_success(self):
        self.assertTrue(mail.mail_ready());self.opener.open.assert_not_called()
    def test_14_worker_delivery_uses_https(self):
        from mail_worker import deliver
        deliver({'email':'owner@example.test','subject':'Fiktive Nachricht','body':'Keine Originaldaten','message_id':'<test-worker@example.test>'});self.opener.open.assert_called_once();self.assertEqual(json.loads(self.request().data)['to'],['owner@example.test'])

if __name__=='__main__':unittest.main(verbosity=2)
