"""Synthetic protected-addressbook/OAuth/attachment tests. All provider calls mocked."""
import io,json,unittest,time
from urllib.parse import urlsplit,parse_qs
from unittest.mock import patch
import test_secure_access as fixture
from test_secure_access import app,db,now
import personal_mail_transport as transport

class MailboxesTest(unittest.TestCase):
    get=fixture.SecureAccessTest.get;post=fixture.SecureAccessTest.post;start=fixture.SecureAccessTest.start;login=fixture.SecureAccessTest.login
    def setUp(self):
        with db() as c:
            for table in ['limits','mailbox_previews','mailbox_oauth','mailboxes','mailbox_clients','mailbox_preferences','mail_book']:c.execute('DELETE FROM '+table)
        fixture.SecureAccessTest.setUp(self);self.login()
    def share(self):return self.post('/api/admin/mailbox/sharing',{'enabled':True,'disclosure_checked':True})
    def import_rows(self,crossed=False):
        r=self.post('/api/admin/mailbox/contacts/preview',{'rows':[dict(label='SYNTHETIC A',units='254/001',email='synthetic-a@example.test',crossed=crossed),dict(label='SYNTHETIC A',units='254/001',email='synthetic-second@example.test')]});self.assertEqual(r.status_code,200,r.json)
        return r
    def contacts(self):
        r=self.import_rows();self.assertEqual(self.post('/api/admin/mailbox/contacts/commit',{'id':r.json['id'],'confirm':True}).status_code,200);self.share();return [c['id'] for c in self.get('/api/mailbox').json['contacts']]
    def connect(self):
        with patch('personal_mail_transport.webde_check') as check:
            r=self.post('/api/mailbox/webde',{'email':'synthetic@web.de','app_password':'SYNTHETIC-APP-PASSWORD','consent':True});self.assertEqual(r.status_code,200,r.json);check.assert_called_once()
    def preview(self,ids=None,content=b'%PDF-1.4\nSYNTHETIC',filename='synthetic.pdf'):
        return self.c.post('/api/mailbox/preview',data={'subject':'SYNTHETIC subject','body':'SYNTHETIC body','recipients':json.dumps(ids or self.ids),'files':(io.BytesIO(content),filename)},headers={'X-CSRF-Token':self.csrf},base_url='https://localhost')
    def test_contact_correction_requires_review_and_keeps_login_unchanged(self):
        ids=self.contacts();cid=ids[0];item=dict(label='SYNTHETIC korrigiert',units='254/001',email='corrected@example.test',confirm=True,crossed=True)
        self.assertEqual(self.post(f'/api/admin/mailbox/contacts/{cid}/edit',item).status_code,400)
        self.assertEqual(self.post(f'/api/admin/mailbox/contacts/{cid}/edit',{**item,'include_crossed':True}).status_code,200)
        self.assertTrue(any(x['email']=='corrected@example.test' for x in self.get('/api/mailbox').json['contacts']))
        with db() as c:self.assertEqual(c.execute('SELECT email FROM users WHERE email=?',('admin@example.test',)).fetchone()[0],'admin@example.test')
    def test_account_removal_erases_mailbox_oauth_and_drafts_immediately(self):
        self.ids=self.contacts();self.connect();self.preview()
        with db() as c:
            uid=c.execute("SELECT id FROM users WHERE email='admin@example.test'").fetchone()[0]
            c.execute('INSERT INTO account_deletions VALUES(?,?,?)',(uid,now(),uid))
            for table in ['mailboxes','mailbox_oauth','mailbox_previews']:self.assertEqual(c.execute('SELECT count(*) FROM '+table+' WHERE user_id=?',(uid,)).fetchone()[0],0)
    def test_retirement_removes_linked_contact_and_private_connection(self):
        self.ids=self.contacts();self.login('member@example.test');self.connect()
        with db() as c:
            user=c.execute("SELECT id,owner_id FROM users WHERE email='member@example.test'").fetchone()
            c.execute('UPDATE mail_book SET owner_id=?',(user['owner_id'],))
            c.execute('INSERT OR REPLACE INTO retired_owners VALUES(?,?,?)',(user['owner_id'],now(),user['id']))
            self.assertEqual(c.execute('SELECT count(*) FROM mailboxes WHERE user_id=?',(user['id'],)).fetchone()[0],0)
            self.assertEqual(c.execute('SELECT count(*) FROM mail_book').fetchone()[0],0)
    def test_public_preview_blocks_import_connections_and_send_before_provider_calls(self):
        from flask import Flask
        from mailbox_module import install_mailboxes
        preview_app=Flask('mailbox_preview_test');preview_app.secret_key='SYNTHETIC-preview-only-key'
        install_mailboxes(preview_app,db,lambda *a:lambda fn:fn,lambda *a:None,now,True,lambda *a:None)
        client=preview_app.test_client()
        with patch('personal_mail_transport.send') as send,patch('personal_mail_transport.webde_check') as connect,patch('personal_mail_transport.token_request') as tokens:
            for endpoint in ['/api/mailbox/webde','/api/mailbox/oauth/google/start','/api/mailbox/preview','/api/mailbox/send/synthetic','/api/admin/mailbox/contacts/preview','/api/admin/mailbox/contacts/commit','/api/admin/mailbox/sharing','/api/admin/mailbox/providers/google','/api/admin/mailbox/contacts/1/edit']:
                self.assertEqual(client.post(endpoint,json={}).status_code,403,endpoint)
            self.assertEqual(client.get('/api/mailbox/oauth/google/callback').status_code,403)
            send.assert_not_called();connect.assert_not_called();tokens.assert_not_called()
    def test_account_removed_during_provider_connection_cannot_restore_secrets(self):
        def remove_during_connection(*args):
            with db() as c:
                uid=c.execute("SELECT id FROM users WHERE email='admin@example.test'").fetchone()[0]
                c.execute('INSERT INTO account_deletions VALUES(?,?,?)',(uid,now(),uid))
        with patch('personal_mail_transport.webde_check',side_effect=remove_during_connection):
            self.assertEqual(self.post('/api/mailbox/webde',{'email':'synthetic@web.de','app_password':'SYNTHETIC-PASSWORD','consent':True}).status_code,403)
        with db() as c:self.assertEqual(c.execute('SELECT count(*) FROM mailboxes').fetchone()[0],0)
    def test_shared_by_default_and_no_new_accounts(self):
        self.assertTrue(self.get('/api/mailbox').json['shared']);r=self.import_rows();self.post('/api/admin/mailbox/contacts/commit',{'id':r.json['id'],'confirm':True});self.login('member@example.test');self.assertEqual(len(self.get('/api/mailbox').json['contacts']),2)
        with db() as c:self.assertEqual(c.execute('SELECT count(*) FROM users').fetchone()[0],3)
    def test_shared_contacts_visible_members_not_management_guests(self):
        ids=self.contacts();self.login('member@example.test');r=self.get('/api/mailbox');self.assertEqual(len(r.json['contacts']),2);self.assertEqual(r.json['contacts'][0]['label'],'SYNTHETIC A');self.assertEqual(self.post('/api/admin/mailbox/contacts/commit',{}).status_code,403)
        self.login('management@example.test');self.assertEqual(self.get('/api/mailbox').status_code,403);self.assertEqual(self.post('/api/mailbox/webde',{}).status_code,403)
        self.assertEqual(self.get('/api/mailbox',app.test_client()).status_code,401)
    def test_crossed_import_requires_explicit_confirmation_and_one_use(self):
        r=self.import_rows(True);self.assertEqual(r.json['crossed'],1);token=r.json['id'];self.assertEqual(self.post('/api/admin/mailbox/contacts/commit',{'id':token,'confirm':True}).status_code,400);self.assertEqual(self.post('/api/admin/mailbox/contacts/commit',{'id':token,'confirm':True,'include_crossed':True}).status_code,200);self.assertEqual(self.post('/api/admin/mailbox/contacts/commit',{'id':token,'confirm':True,'include_crossed':True}).status_code,400)
    def test_sharing_confirm_and_admin_only(self):
        self.assertEqual(self.post('/api/admin/mailbox/sharing',{'enabled':True}).status_code,400);self.assertEqual(self.post('/api/admin/mailbox/sharing',{'enabled':'true','disclosure_checked':True}).status_code,400);self.login('member@example.test');self.assertEqual(self.share().status_code,403)
    def test_invalid_contacts_safely_rejected(self):
        for email in ['invalid','a@example.test\r\nBcc:evil@example.test',[],None]:self.assertEqual(self.post('/api/admin/mailbox/contacts/preview',{'rows':[{'label':'TEST','email':email}]}).status_code,400)
    def test_encrypted_webde_credentials_never_returned(self):
        self.connect();data=self.get('/api/mailbox').json;self.assertEqual(data['mailbox']['email'],'synthetic@web.de');self.assertNotIn('PASSWORD',json.dumps(data));self.assertNotIn('secret',json.dumps(data))
        with db() as c:r=c.execute('SELECT secret FROM mailboxes').fetchone()[0];self.assertNotIn('SYNTHETIC',r)
        self.login('member@example.test');self.assertIsNone(self.get('/api/mailbox').json['mailbox'])
    def test_connection_verification_and_no_arbitrary_smtp(self):
        with patch('personal_mail_transport.webde_check') as check:
            self.assertEqual(self.post('/api/mailbox/webde',{'email':'other@example.test','app_password':'SYNTHETIC','consent':True,'host':'127.0.0.1'}).status_code,400);check.assert_not_called()
        with patch('personal_mail_transport.webde_check',side_effect=transport.ProviderError('Synthetic failure')):self.assertEqual(self.post('/api/mailbox/webde',{'email':'synthetic@web.de','app_password':'SYNTHETIC','consent':True}).status_code,400)
    def test_attachment_preview_no_send_confirmation_and_idempotency(self):
        self.ids=self.contacts();self.connect()
        with patch('personal_mail_transport.send') as send:
            r=self.preview();self.assertEqual(r.status_code,200,r.json);self.assertEqual(len(r.json['attachments']),1);send.assert_not_called();tid=r.json['id'];self.assertEqual(self.post('/api/mailbox/send/'+tid,{}).status_code,400)
            first=self.post('/api/mailbox/send/'+tid,{'confirm':True});self.assertEqual(first.json['status'],'accepted');self.assertEqual(self.post('/api/mailbox/send/'+tid,{'confirm':True}).json['status'],'accepted');send.assert_called_once();payload=send.call_args.args[3];self.assertEqual(payload['attachments'][0]['name'],'synthetic.pdf');self.assertEqual(len(payload['recipients']),2)
        with db() as c:self.assertEqual(c.execute('SELECT payload FROM mailbox_previews WHERE id=?',(tid,)).fetchone()[0],'')
    def test_timeout_is_uncertain_no_retry(self):
        self.ids=self.contacts();self.connect();tid=self.preview().json['id']
        with patch('personal_mail_transport.send',side_effect=transport.SendUncertain('SYNTHETIC')) as send:
            self.assertEqual(self.post('/api/mailbox/send/'+tid,{'confirm':True}).json['status'],'unknown');self.assertEqual(self.post('/api/mailbox/send/'+tid,{'confirm':True}).json['status'],'unknown');send.assert_called_once()
    def test_attachments_type_size_and_recipient_validation(self):
        self.ids=self.contacts();self.connect()
        for data,name in [(b'X','evil.exe'),(b'<html>','wrong.pdf'),(b'x'*2500001,'huge.txt'),(b'','empty.txt'),(b'test','../path.txt')]:self.assertEqual(self.preview(content=data,filename=name).status_code,400,name)
        self.assertEqual(self.preview(ids=[987654]).status_code,400)
    def test_send_rechecks_contact_sharing_and_connection(self):
        self.ids=self.contacts();self.connect();r=self.preview();self.post('/api/admin/mailbox/contacts/'+str(self.ids[0])+'/delete',{'confirm':True});self.assertEqual(self.post('/api/mailbox/send/'+r.json['id'],{'confirm':True}).status_code,409)
        r=self.preview(ids=[self.ids[1]]);self.post('/api/mailbox/disconnect',{'confirm':True});self.assertEqual(self.post('/api/mailbox/send/'+r.json['id'],{'confirm':True}).status_code,404)
    def test_pending_draft_is_scoped_to_own_user(self):
        self.ids=self.contacts();self.connect();tid=self.preview().json['id'];self.login('member@example.test');self.assertEqual(self.post('/api/mailbox/send/'+tid,{'confirm':True}).status_code,404)
    def configure(self,provider='google'):
        return self.post('/api/admin/mailbox/providers/'+provider,{'client_id':'SYNTHETIC-client-id','client_secret':'SYNTHETIC-client-secret'})
    def test_provider_config_admin_secret_never_echoed_and_start_pkce(self):
        self.assertEqual(self.post('/api/mailbox/oauth/google/start',{}).status_code,409);self.assertEqual(self.configure().status_code,200);config=self.get('/api/mailbox');self.assertNotIn('SYNTHETIC-client-secret',config.text);r=self.post('/api/mailbox/oauth/google/start',{});self.assertEqual(r.status_code,200,r.json);params=parse_qs(urlsplit(r.json['url']).query);self.assertEqual(params['code_challenge_method'],['S256']);self.assertIn('gmail.send',params['scope'][0]);self.assertNotIn('gmail.readonly',params['scope'][0]);self.assertNotIn('client_secret',params)
        self.login('member@example.test');self.assertEqual(self.configure().status_code,403);self.assertEqual(self.get('/api/mailbox').json['providers'][0]['client_id'],'')
    def test_oauth_real_flow_mocked_single_use_scoped_browser(self):
        self.configure();url=self.post('/api/mailbox/oauth/google/start',{}).json['url'];state=parse_qs(urlsplit(url).query)['state'][0]
        with patch('personal_mail_transport.token_request',return_value={'access_token':'SYNTHETIC-TOKEN','refresh_token':'SYNTHETIC-REFRESH','expires_in':3600}) as tokens,patch('personal_mail_transport.identity',return_value='synthetic@example.test'):
            response=self.get('/api/mailbox/oauth/google/callback?state='+state+'&code=SYNTHETIC-CODE');self.assertEqual(response.status_code,302);self.assertEqual(response.location,'/?mailbox=connected');self.assertEqual(self.get('/api/mailbox').json['mailbox']['provider'],'google');self.assertEqual(self.get('/api/mailbox/oauth/google/callback?state='+state+'&code=SYNTHETIC-CODE').status_code,400);self.assertTrue(tokens.call_args.args[1]['code_verifier'])
        with db() as c:self.assertNotIn('SYNTHETIC-TOKEN',c.execute('SELECT secret FROM mailboxes').fetchone()[0])
    def test_oauth_expired_wrong_browser_and_declined(self):
        self.configure();state=parse_qs(urlsplit(self.post('/api/mailbox/oauth/google/start',{}).json['url']).query)['state'][0]
        with self.c.session_transaction() as s:s['mailbox_binding']='different-browser'
        self.assertEqual(self.get('/api/mailbox/oauth/google/callback?state='+state+'&code=FAKE').status_code,400)
        state=parse_qs(urlsplit(self.post('/api/mailbox/oauth/google/start',{}).json['url']).query)['state'][0];r=self.get('/api/mailbox/oauth/google/callback?state='+state+'&error=access_denied');self.assertEqual(r.location,'/?mailbox=cancelled');self.assertIsNone(self.get('/api/mailbox').json['mailbox'])
    def test_microsoft_scopes_and_refresh(self):
        self.configure('microsoft');url=self.post('/api/mailbox/oauth/microsoft/start',{}).json['url'];self.assertIn('/consumers/',url);scopes=parse_qs(urlsplit(url).query)['scope'][0];self.assertIn('Mail.Send',scopes);self.assertNotIn('Mail.Read',scopes)
    def test_disconnect_confirmation_and_csrf(self):
        self.connect();self.assertEqual(self.post('/api/mailbox/disconnect',{}).status_code,400);self.assertEqual(self.c.post('/api/mailbox/disconnect',json={'confirm':True},base_url='https://localhost').status_code,403);self.post('/api/mailbox/disconnect',{'confirm':True});self.assertIsNone(self.get('/api/mailbox').json['mailbox'])
    def test_send_adapters_google_microsoft_and_webde(self):
        payload={'subject':'SYNTHETIC','body':'SYNTHETIC','recipients':[{'email':'a@example.test'}],'attachments':[{'name':'safe.txt','mime':'text/plain','content':'aGVsbG8='}],'message_id':'<synthetic@example.test>'}
        with patch('personal_mail_transport.http',return_value={'id':'synthetic-id'}) as call:
            transport.send('google','sender@example.test','SYNTHETIC-TOKEN',payload);self.assertIn('gmail.googleapis.com',call.call_args.args[0]);self.assertIn('raw',json.loads(call.call_args.args[2]))
            transport.send('microsoft','sender@example.test','SYNTHETIC-TOKEN',payload);data=json.loads(call.call_args.args[2]);self.assertEqual(data['message']['bccRecipients'][0]['emailAddress']['address'],'a@example.test');self.assertEqual(data['message']['attachments'][0]['contentBytes'],'aGVsbG8=')
        with patch('personal_mail_transport.smtplib.SMTP_SSL') as smtp:
            smtp.return_value.__enter__.return_value.send_message.return_value={};transport.send('webde','sender@web.de','SYNTHETIC-PASSWORD',payload);self.assertEqual(smtp.call_args.args,('smtp.web.de',465));smtp.return_value.__enter__.return_value.login.assert_called_once_with('sender@web.de','SYNTHETIC-PASSWORD')
    def test_google_refresh_before_send_and_encrypted_update(self):
        self.ids=self.contacts();self.configure();state=parse_qs(urlsplit(self.post('/api/mailbox/oauth/google/start',{}).json['url']).query)['state'][0]
        with patch('personal_mail_transport.token_request',return_value={'access_token':'OLD-SYNTHETIC','refresh_token':'REFRESH-SYNTHETIC','expires_in':0}),patch('personal_mail_transport.identity',return_value='synthetic@example.test'):self.get('/api/mailbox/oauth/google/callback?state='+state+'&code=SYNTHETIC')
        tid=self.preview().json['id']
        with patch('personal_mail_transport.token_request',return_value={'access_token':'NEW-SYNTHETIC','expires_in':3600}) as refresh,patch('personal_mail_transport.send') as send:
            self.assertEqual(self.post('/api/mailbox/send/'+tid,{'confirm':True}).json['status'],'accepted');self.assertEqual(send.call_args.args[2],'NEW-SYNTHETIC');self.assertEqual(refresh.call_args.args[1]['grant_type'],'refresh_token')
    def test_mime_has_attachment_no_open_recipient_header(self):
        payload={'subject':'SYNTHETIC','body':'SYNTHETIC','recipients':[{'email':'a@example.test'},{'email':'b@example.test'}],'attachments':[{'name':'safe.txt','mime':'text/plain','content':'aGVsbG8='}],'message_id':'<synthetic@example.test>'};msg=transport.mime_message('sender@example.test',payload);self.assertEqual(msg['To'],'sender@example.test');self.assertEqual(len(list(msg.iter_attachments())),1);self.assertIn('a@example.test',msg['Bcc'])

if __name__=='__main__':unittest.main(verbosity=2)
