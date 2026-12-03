"""Owner portal mail without personal mailbox. Synthetic Flask transport and mocked providers."""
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
    form=pg.locator('#secure-login-form');form.locator('[name=email]').fill('member@example.test');form.locator('[name=password]').fill('Testpassword-1234');form.locator('button[type=submit]').click();pg.locator('#secure-otp-form').wait_for();pg.locator('#secure-code').fill(re.search(r'\b\d{8}\b',f.sent[-1][2])[0]);pg.locator('#secure-otp-form button').click();pg.locator('.app-shell').wait_for();pg.evaluate("page='mail';render()")
    expect(pg.locator('.mailbox-portal-card')).to_contain_text('Bereit');expect(pg.locator('.mailbox-portal-card')).to_contain_text('portal@example.test');expect(pg.locator('#mailbox-delivery-mode')).to_have_value('portal');expect(pg.locator('#mailbox-compose-form [type=submit]')).to_be_enabled();assert pg.evaluate('mailboxData.mailbox') is None
    pg.locator('#mailbox-delivery-mode').select_option('personal');expect(pg.locator('#mailbox-compose-form [type=submit]')).to_be_disabled();pg.locator('#mailbox-delivery-mode').select_option('portal');expect(pg.locator('#mailbox-compose-form [type=submit]')).to_be_enabled()
    pg.locator('[data-mailbox-select-all]').click();expect(pg.locator('#mailbox-selected-count')).to_have_text('2 ausgewählt');form=pg.locator('#mailbox-compose-form');form.locator('[name=subject]').fill('SYNTHETIC Information für alle');form.locator('[name=body]').fill('SYNTHETIC aus dem Portal, ohne Postfachanmeldung.');form.locator('[name=files]').set_input_files({'name':'synthetic.pdf','mimeType':'application/pdf','buffer':synthetic_pdf()});sender.assert_not_called()
    pg.screenshot(path='artifacts/portalversand-eigentuemer-desktop.png',full_page=True)
    for width in [320,390,768,1440]:
        pg.set_viewport_size({'width':width,'height':900});assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth'),width
    pg.set_viewport_size({'width':390,'height':844});pg.screenshot(path='artifacts/portalversand-eigentuemer-mobil.png',full_page=True);form.locator('[type=submit]').click();expect(pg.locator('#mailbox-send-confirm')).to_be_visible();expect(pg.locator('.modal')).to_contain_text('member@example.test');expect(pg.locator('.modal')).to_contain_text('Portaladresse erhält');expect(pg.locator('#mailbox-send-confirm [type=submit]')).to_have_text('Jetzt über Hauskreis senden');sender.assert_not_called();pg.locator('#mailbox-send-confirm [name=confirm]').check();pg.locator('#mailbox-send-confirm [type=submit]').click();expect(pg.locator('.mailbox-send-history')).to_contain_text('Vom Anbieter angenommen');sender.assert_called_once();payload=sender.call_args.args[0];assert len(payload['recipients'])==2 and payload['reply_to']=='member@example.test' and len(payload['attachments'])==1;expect(pg.locator('#mailbox-selected-count')).to_have_text('0 ausgewählt')
    assert not errors,errors;assert not pg.evaluate('window.cspViolations'),pg.evaluate('window.cspViolations');browser.close()
f.doCleanups()
print('Portal mail browser PASS: approved owner without mailbox sends to all published synthetic contacts after review/confirmation; portal sender, reply address, BCC-copy disclosure, attachment, disabled personal path, 320–1440, no JS/CSP errors. No real provider calls/mail.')
