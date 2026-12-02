"""Browser: kein Terminal, Adminfreigabe, eigenes Passwort, E-Mail-OTP. Alles synthetisch."""
from pathlib import Path
from urllib.parse import urlsplit
import re
from playwright.sync_api import sync_playwright,expect
from test_secure_access import SecureAccessTest,db
from test_support import synthetic_pdf
fixture=SecureAccessTest();fixture.setUp();client=fixture.c;Path('artifacts').mkdir(exist_ok=True)
EMAIL='synthetic-new-management@example.test';PASSWORD='Own-new-management-password-123!'
with db() as c:original_accounts=[tuple(r) for r in c.execute('SELECT * FROM users ORDER BY id')]
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--no-sandbox']);pg=browser.new_page(viewport={'width':1440,'height':1000});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
    def handle(route):
        req=route.request;url=urlsplit(req.url);headers={k:v for k,v in req.headers.items() if k.lower() not in ['host','cookie','content-length']}
        r=client.open(url.path+('?' + url.query if url.query else ''),method=req.method,data=req.post_data_buffer,headers=headers,base_url='https://localhost')
        route.fulfill(status=r.status_code,headers={k:v for k,v in r.headers.items() if k.lower() not in ['set-cookie','content-length']},body=r.data);r.close()
    pg.add_init_script("window.cspViolations=[];document.addEventListener('securitypolicyviolation',e=>window.cspViolations.push(e.violatedDirective))");pg.route('https://localhost/**',handle)
    def admin_login():
        pg.goto('https://localhost/?portal=admin');pg.locator('#secure-login-form').wait_for();pg.locator('#secure-login-form [name=email]').fill('admin@example.test');pg.locator('#secure-login-form [name=password]').fill('Testpassword-1234');pg.locator('#secure-login-form button[type=submit]').click();pg.locator('#secure-otp-form').wait_for();pg.locator('#secure-code').fill(re.search(r'\b\d{8}\b',fixture.sent[-1][2])[0]);pg.locator('#secure-otp-form button').click();pg.locator('.app-shell').wait_for()
    def logout():
        token=pg.evaluate('S.csrf');client.post('/api/logout',json={},headers={'X-CSRF-Token':token},base_url='https://localhost');pg.goto('https://localhost/')
    admin_login();pg.locator('[data-page=access]').click();pg.locator('[data-management-setup]').click();f=pg.locator('#access-management-setup-form');f.locator('[name=name]').fill('SYNTHETIC Management');f.locator('[name=email]').fill('admin@example.test');f.locator('[name=identity_checked]').check();f.locator('button[type=submit]').click();pg.get_by_text('Diese E-Mail gehört bereits zu einem Konto.',exact=False).wait_for();assert f.count()==1
    f.locator('[name=email]').fill(EMAIL);before=len(fixture.sent);f.locator('button[type=submit]').click();pg.get_by_role('heading',name='Freigabe vorbereitet – Passwort setzt der Empfänger').wait_for();assert len(fixture.sent)==before
    url=pg.locator('[aria-label=Aktivierungslink]').input_value();assert '?portal=management&activate=1' in url;assert 'token=' not in url
    with db() as c:assert c.execute('SELECT count(*) FROM users').fetchone()[0]==3
    pg.get_by_role('button',name='Fenster schließen',exact=True).click();pg.locator('[data-management-revoke]').wait_for();pg.locator('#toasts').evaluate('e=>e.replaceChildren()');pg.screenshot(path='artifacts/verwaltung-einrichten-admin-desktop.png',full_page=True)
    pg.set_viewport_size({'width':390,'height':844});assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth');pg.screenshot(path='artifacts/verwaltung-einrichten-admin-mobil.png',full_page=True)
    logout();pg.goto(url);pg.locator('#secure-register-form').wait_for();assert pg.locator('#secure-register-form [name=portal]').input_value()=='management';expect(pg.locator('.portal-heading h2')).to_contain_text('Verwaltungszugang')
    for width in [320,390,768,1440]:
        pg.set_viewport_size({'width':width,'height':900});assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth'),width
    pg.set_viewport_size({'width':390,'height':844});pg.screenshot(path='artifacts/verwaltung-selbst-aktivieren-mobil.png',full_page=True)
    form=pg.locator('#secure-register-form');form.locator('[name=email]').fill(EMAIL);form.locator('[name=password]').fill(PASSWORD);form.locator('[name=terms]').check();form.locator('button:not([type]),button[type=submit]').click();pg.locator('#secure-otp-form').wait_for();assert fixture.sent[-1][0]==EMAIL
    assert client.get('/api/state',base_url='https://localhost').status_code==401
    pg.locator('#secure-code').fill(re.search(r'\b\d{8}\b',fixture.sent[-1][2])[0]);pg.locator('#secure-otp-form button').click();pg.locator('.manager-shell').wait_for();assert pg.locator('.sidebar,[data-page=access],[data-page=discussions],[data-page=polls]').count()==0
    assert pg.evaluate('S.user.role')=='management';assert pg.evaluate('S.user.owner_id') is None;assert pg.evaluate('S.user.can_vote')==0
    pg.locator('[data-manager-upload]').click();f=pg.locator('#manager-invoice-form');f.locator('[name=file]').set_input_files({'name':'SYNTHETIC-invoice.pdf','mimeType':'application/pdf','buffer':synthetic_pdf()});f.locator('[name=document_year]').fill('2025');f.locator('[name=privacy_checked]').check();f.locator('button[type=submit]').click();pg.locator('.invoice-card').wait_for();expect(pg.locator('.invoice-status')).to_have_text('Prüfung offen')
    logout();pg.set_viewport_size({'width':1440,'height':1000});admin_login();pg.locator('[data-page=access]').click();pg.locator('[data-access-owner]').first.wait_for();assert pg.locator('[data-management-revoke]').count()==0
    # Zweite noch nicht aktivierte Freigabe lässt sich im Programm zurücknehmen.
    pg.locator('[data-management-setup]').click();f=pg.locator('#access-management-setup-form');f.locator('[name=name]').fill('SYNTHETIC second management');f.locator('[name=email]').fill('synthetic-second@example.test');f.locator('[name=identity_checked]').check();f.locator('button[type=submit]').click();pg.get_by_role('heading',name='Freigabe vorbereitet – Passwort setzt der Empfänger').wait_for();pg.get_by_role('button',name='Fenster schließen',exact=True).click();pg.locator('[data-management-revoke]').wait_for();pg.on('dialog',lambda d:d.accept());pg.locator('[data-management-revoke]').click();expect(pg.locator('[data-management-revoke]')).to_have_count(0)
    with db() as c:assert [tuple(r) for r in c.execute('SELECT * FROM users WHERE id<=3 ORDER BY id')]==original_accounts
    assert not pg.evaluate('window.cspViolations'),pg.evaluate('window.cspViolations');assert not errors,errors;browser.close()
fixture.doCleanups()
print('Verwaltungs-Einrichtung ohne Terminal bestanden: Adminfreigabe, Schutz bestehender Konten, keine E-Mail bei Freigabe, generischer Aktivierungslink, eigenes Passwort und E-Mail-OTP, nur Rechnungseingang, PDF-Upload, Freigabe zurücknehmen, mobile Ansichten. Ausschließlich synthetische Konten, kein echter Versand.')
