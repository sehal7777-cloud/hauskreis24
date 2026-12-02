"""Synthetic browser: upload -> match -> one batch grant; no provider or real owner data."""
from pathlib import Path
from urllib.parse import urlsplit
import re
from playwright.sync_api import sync_playwright,expect
from test_secure_access import SecureAccessTest,db,now
fixture=SecureAccessTest();fixture.setUp();client=fixture.c;Path('artifacts').mkdir(exist_ok=True)
with db() as c:
    c.execute("UPDATE owners SET units='254/001',email='' WHERE id=1");c.execute("UPDATE owners SET units='254/002',email='' WHERE id=2");c.execute('UPDATE users SET approved=0 WHERE id=3');c.execute('DELETE FROM owner_access')
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--no-sandbox']);pg=browser.new_page(viewport={'width':1440,'height':1000});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
    def handle(route):
        req=route.request;u=urlsplit(req.url);r=client.open(u.path+('?' + u.query if u.query else ''),method=req.method,data=req.post_data_buffer,headers={k:v for k,v in req.headers.items() if k.lower() not in ['host','cookie','content-length']},base_url='https://localhost');route.fulfill(status=r.status_code,headers={k:v for k,v in r.headers.items() if k.lower() not in ['set-cookie','content-length']},body=r.data);r.close()
    pg.add_init_script("window.cspViolations=[];document.addEventListener('securitypolicyviolation',e=>window.cspViolations.push(e.violatedDirective))");pg.route('https://localhost/**',handle);pg.goto('https://localhost/?portal=admin')
    f=pg.locator('#secure-login-form');f.locator('[name=email]').fill('admin@example.test');f.locator('[name=password]').fill('Testpassword-1234');f.locator('button[type=submit]').click();pg.locator('#secure-otp-form').wait_for();pg.locator('#secure-code').fill(re.search(r'\b\d{8}\b',fixture.sent[-1][2])[0]);pg.locator('#secure-otp-form button').click();pg.locator('.app-shell').wait_for();pg.locator('[data-page=access]').first.click();f=pg.locator('#access-csv-upload-form');f.wait_for()
    csv='label;units;email;crossed\nTestpartei 1;254/001;member@example.test;nein\nTestpartei 2;254/002;invite@example.test;nein\nUnknown;254/999;unknown@example.test;nein\n'
    f.locator('[name=file]').set_input_files({'name':'SYNTHETIC.csv','mimeType':'text/csv','buffer':csv.encode('utf-8-sig')});f.locator('button[type=submit]').click();pg.locator('#access-csv-confirm-form').wait_for();expect(pg.locator('.access-csv-results tbody tr')).to_have_count(2);expect(pg.locator('.access-csv-exceptions')).to_contain_text('1 Zeilen');expect(pg.locator('#access-csv-confirm-form button')).to_have_text('Alle 2 passenden Eigentümer freigeben')
    with db() as c:assert c.execute('SELECT approved FROM users WHERE id=3').fetchone()[0]==0;assert c.execute('SELECT count(*) FROM owner_access').fetchone()[0]==0
    pg.screenshot(path='artifacts/csv-freigabe-vorschau-desktop.png',full_page=True);f=pg.locator('#access-csv-confirm-form');f.locator('[name=identity_checked]').check();f.locator('button[type=submit]').click();expect(pg.locator('.modal')).to_contain_text('Sammelfreigabe abgeschlossen');expect(pg.locator('.modal')).to_contain_text('2 Eigentümerparteien zugelassen')
    with db() as c:
        assert c.execute('SELECT count(*) FROM owner_access WHERE active=1').fetchone()[0]==2;assert c.execute('SELECT approved FROM users WHERE id=3').fetchone()[0]==1;assert c.execute('SELECT count(*) FROM users').fetchone()[0]==3;assert c.execute("SELECT count(*) FROM users WHERE role='management'").fetchone()[0]==1
    assert len(fixture.sent)==1 # Only synthetic admin OTP.
    pg.locator('.modal button[data-act=close]').last.click();expect(pg.locator('[data-access-owner="1"]').locator('xpath=ancestor::tr')).to_contain_text('member@example.test');expect(pg.locator('[data-access-owner="2"]').locator('xpath=ancestor::tr')).to_contain_text('Zugelassen')
    for width in [320,390,768,1440]:
        pg.set_viewport_size({'width':width,'height':900});assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth'),width
    pg.set_viewport_size({'width':390,'height':844});pg.locator('.access-csv-card').scroll_into_view_if_needed();pg.screenshot(path='artifacts/csv-freigabe-mobil.png',full_page=True)
    # Source crossing and replacement each get a single global extra checkbox, not per-owner forms.
    f=pg.locator('#access-csv-upload-form');f.locator('[name=file]').set_input_files({'name':'SYNTHETIC.csv','mimeType':'text/csv','buffer':b'email;units;crossed\nreplacement@example.test;254/002;ja\n'});f.locator('button[type=submit]').click();f=pg.locator('#access-csv-confirm-form');f.wait_for();expect(f.locator('[name=replace_existing]')).to_have_count(1);expect(f.locator('[name=include_crossed]')).to_have_count(1)
    assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth');assert not errors,errors;assert not pg.evaluate('window.cspViolations'),pg.evaluate('window.cspViolations');browser.close()
fixture.doCleanups();print('Access CSV browser PASS: upload in Zugangsschutz, automatic existing-party match, grouped preview/exceptions, no side effects before review, one batch button grants two parties and activates only existing matching account, no new accounts/mail/role changes, global crossed/replacement confirmation, 320–1440 widths, no JS/CSP errors. Synthetic only.')
