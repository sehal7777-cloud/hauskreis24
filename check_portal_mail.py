"""Admin-only portal mail without personal mailbox. Synthetic Flask transport and mocked providers."""
from pathlib import Path
from urllib.parse import urlsplit
from unittest.mock import patch
import re
from playwright.sync_api import sync_playwright,expect
from test_portal_mail import PortalMailTest
from test_support import synthetic_pdf
f=PortalMailTest();f.setUp();client=f.c;f.post('/api/logout',{});Path('artifacts').mkdir(exist_ok=True)
with patch('portal_mail_transport.send',side_effect=f.accepted) as sender,sync_playwright() as p:
    browser=p.chromium.launch(args=['--no-sandbox']);pg=browser.new_page(viewport={'width':1440,'height':1000});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
    def handle(route):
        req=route.request;u=urlsplit(req.url);r=client.open(u.path+('?' + u.query if u.query else ''),method=req.method,data=req.post_data_buffer,headers={k:v for k,v in req.headers.items() if k.lower() not in ['host','cookie','content-length']},base_url='https://localhost');route.fulfill(status=r.status_code,headers={k:v for k,v in r.headers.items() if k.lower() not in ['set-cookie','content-length']},body=r.data);r.close()
    pg.add_init_script("window.cspViolations=[];document.addEventListener('securitypolicyviolation',e=>window.cspViolations.push(e.violatedDirective))");pg.route('https://localhost/**',handle);pg.goto('https://localhost/?portal=owner')
    def login(email,portal_kind):
        pg.evaluate(f"portalKind='{portal_kind}';renderAuth()")
        form=pg.locator('#secure-login-form');form.locator('[name=email]').fill(email);form.locator('[name=password]').fill('Testpassword-1234');form.locator('button[type=submit]').click();pg.locator('#secure-otp-form').wait_for();pg.locator('#secure-code').fill(re.search(r'\b\d{8}\b',f.sent[-1][2])[0]);pg.locator('#secure-otp-form button').click();pg.locator('.app-shell').wait_for();pg.evaluate("page='mail';render()")
    login('member@example.test','owner');expect(pg.locator('#mailbox-delivery-mode')).to_have_value('personal');expect(pg.locator('#mailbox-delivery-mode option[value=portal],.mailbox-portal-card')).to_have_count(0);expect(pg.locator('#mailbox-compose-form [type=submit]')).to_be_disabled();expect(pg.locator('[data-mailbox-connect=google]')).to_be_disabled();expect(pg.locator('.mailbox-provider-status').first).to_contain_text('Anbieter-App');expect(pg.locator('[data-mailbox-setup]')).to_have_count(0);assert pg.evaluate('mailboxData.portal.allowed') is False
    pg.evaluate("(async()=>{await api('logout',{});closeModal();authMode='login';await refresh()})()");pg.locator('#secure-login-form').wait_for();login('admin@example.test','admin')
    expect(pg.locator('.mailbox-portal-card')).to_have_count(0);expect(pg.locator('.mailbox-compose>p')).to_contain_text('portal@example.test');expect(pg.locator('.mailbox-compose>p')).to_contain_text('Portal bereit');expect(pg.locator('#mailbox-delivery-mode')).to_have_value('portal');expect(pg.locator('#mailbox-compose-form [type=submit]')).to_be_enabled();assert pg.evaluate('mailboxData.mailbox') is None
    pg.locator('#mailbox-delivery-mode').select_option('personal');expect(pg.locator('#mailbox-compose-form [type=submit]')).to_be_disabled();pg.locator('#mailbox-delivery-mode').select_option('portal');expect(pg.locator('#mailbox-compose-form [type=submit]')).to_be_enabled()
    pg.locator('.mailbox-setup-entry [data-mailbox-setup]').click();expect(pg.locator('.mailbox-setup-root')).to_be_visible();expect(pg.locator('#mailbox-provider-google')).to_be_visible();expect(pg.locator('#mailbox-setup-redirect')).to_have_value('https://localhost/api/mailbox/oauth/google/callback')
    for width in [320,390,768,1440]:
        pg.set_viewport_size({'width':width,'height':900});assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth'),width
    pg.locator('#mailbox-provider-google [name=client_id]').fill('SYNTHETIC-GOOGLE-ID');pg.locator('#mailbox-provider-google [name=client_secret]').fill('SYNTHETIC-CLIENT-SECRET');pg.locator('#mailbox-provider-google [type=submit]').click();expect(pg.locator('.mailbox-setup-root')).to_contain_text('App-Daten lokal gespeichert');expect(pg.locator('#mailbox-provider-google [name=client_secret]')).to_have_value('')
    pg.locator('[data-mailbox-setup-provider=microsoft]').click();expect(pg.locator('#mailbox-provider-microsoft')).to_be_visible();expect(pg.locator('.mailbox-setup-root')).to_contain_text('persönliche Microsoft-Konten')
    pg.locator('[data-mailbox-setup-provider=webde]').click();pg.locator('#mailbox-webde-mode').select_option('starttls587')
    with patch('personal_mail_transport.webde_probe',return_value=dict(status='network',mode='starttls587',host='smtp.web.de',port=587,message='SYNTHETIC SMTP nicht erreichbar, Hosting prüfen')) as probe:
        pg.locator('[data-mailbox-webde-probe]').click();expect(pg.locator('#mailbox-webde-probe-result')).to_contain_text('Hosting prüfen');probe.assert_called_once_with('starttls587')
    pg.locator('[data-mailbox-webde-mode-save]').click();expect(pg.locator('#mailbox-webde-mode')).to_have_value('starttls587');pg.locator('#toasts').evaluate('e=>e.replaceChildren()');pg.screenshot(path='artifacts/mail-einrichtung-admin-desktop.png',full_page=True);pg.set_viewport_size({'width':390,'height':844});pg.screenshot(path='artifacts/mail-einrichtung-admin-mobil.png',full_page=True);pg.locator('#modal-root [data-act=close]').first.click();expect(pg.locator('[data-mailbox-connect=google]')).to_be_enabled()
    pg.locator('[data-mailbox-select-all]').click();expect(pg.locator('#mailbox-selected-count')).to_have_text('2 ausgewählt');form=pg.locator('#mailbox-compose-form');form.locator('[name=subject]').fill('SYNTHETIC Information für alle');form.locator('[name=body]').fill('SYNTHETIC aus dem Portal, ohne Postfachanmeldung.');form.locator('[name=files]').set_input_files({'name':'synthetic.pdf','mimeType':'application/pdf','buffer':synthetic_pdf()});sender.assert_not_called()
    pg.screenshot(path='artifacts/portalversand-admin-desktop.png',full_page=True)
    for width in [320,390,768,1440]:
        pg.set_viewport_size({'width':width,'height':900});assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth'),width
    pg.set_viewport_size({'width':390,'height':844});pg.screenshot(path='artifacts/portalversand-admin-mobil.png',full_page=True);form.locator('[type=submit]').click();expect(pg.locator('#mailbox-send-confirm')).to_be_visible();expect(pg.locator('.modal')).to_contain_text('admin@example.test');expect(pg.locator('.modal')).to_contain_text('Portaladresse erhält');expect(pg.locator('#mailbox-send-confirm [type=submit]')).to_have_text('Jetzt über Hauskreis senden');sender.assert_not_called();pg.locator('#mailbox-send-confirm [name=confirm]').check();pg.locator('#mailbox-send-confirm [type=submit]').click();expect(pg.locator('.mailbox-send-history')).to_contain_text('Vom Anbieter angenommen');sender.assert_called_once();payload=sender.call_args.args[0];assert len(payload['recipients'])==2 and payload['reply_to']=='admin@example.test' and len(payload['attachments'])==1;expect(pg.locator('#mailbox-selected-count')).to_have_text('0 ausgewählt')
    # Permanent inline failure feedback and status recovery, then virtual-clock client timeout.
    import personal_mail_transport as personal
    pg.locator('[data-mailbox-webde]').click()
    form=pg.locator('#mailbox-webde-form');form.locator('[name=email]').fill('synthetic@web.de');form.locator('[name=app_password]').fill('SYNTHETIC-APP-PASSWORD');form.locator('[name=consent]').check()
    with patch('personal_mail_transport.webde_check',side_effect=personal.ProviderError('WEB.DE App-Passwort prüfen. Nichts gespeichert.')):
        form.locator('[type=submit]').click();expect(pg.locator('#mailbox-connect-status')).to_contain_text('App-Passwort');expect(form.locator('[type=submit]')).to_be_enabled();expect(form.locator('[name=app_password]')).to_have_value('')
    pg.locator('[data-mailbox-connect-status]').click();expect(pg.locator('#mailbox-connect-status')).to_contain_text('Noch keine Postfachverbindung gespeichert')
    pending=[]
    def stalled(route):pending.append(route)
    pg.route('https://localhost/api/mailbox/webde',stalled);pg.clock.install();form.locator('[name=app_password]').fill('SYNTHETIC-APP-PASSWORD');form.locator('[type=submit]').click();expect(form.locator('[type=submit]')).to_contain_text('wird geprüft');pg.clock.fast_forward(28100);expect(pg.locator('#mailbox-connect-status')).to_contain_text('28 Sekunden');expect(form.locator('[type=submit]')).to_be_enabled();expect(form.locator('[name=app_password]')).to_have_value('');pg.unroute('https://localhost/api/mailbox/webde',stalled)
    for route in pending:
        try:route.abort()
        except Exception:pass
    pg.locator('[data-mailbox-use-portal]').click();expect(pg.locator('#mailbox-webde-form')).to_have_count(0);expect(pg.locator('#mailbox-delivery-mode')).to_have_value('portal');expect(pg.locator('#mailbox-compose-form [type=submit]')).to_be_enabled()
    assert not errors,errors;assert not pg.evaluate('window.cspViolations'),pg.evaluate('window.cspViolations');browser.close()
f.doCleanups()
print('Portal mail browser PASS: owner has only personal path and disabled Gmail explains missing setup; admin setup wizard saves provider app data, Microsoft instructions, WEB.DE fixed-port diagnostics and selection; top portal card absent; admin without mailbox sends to all published synthetic contacts after review/confirmation; portal sender, reply address, BCC-copy disclosure, attachment, disabled personal path, 320–1440, WEB.DE failure inline with cleared password/status refresh, 28s client timeout restores controls, direct portal fallback; no JS/CSP errors. No real provider calls/mail.')
