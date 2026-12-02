"""Synthetic owner-browser personal plan upload/year replacement regression."""
from pathlib import Path
from urllib.parse import urlsplit
import re
from playwright.sync_api import sync_playwright,expect
from test_secure_access import SecureAccessTest,db
from test_support import synthetic_pdf
fixture=SecureAccessTest();fixture.setUp();client=fixture.c;Path('artifacts').mkdir(exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--no-sandbox']);pg=browser.new_page(viewport={'width':1440,'height':1000});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
    def handle(route):
        req=route.request;u=urlsplit(req.url);r=client.open(u.path+('?' + u.query if u.query else ''),method=req.method,data=req.post_data_buffer,headers={k:v for k,v in req.headers.items() if k.lower() not in ['host','cookie','content-length']},base_url='https://localhost');route.fulfill(status=r.status_code,headers={k:v for k,v in r.headers.items() if k.lower() not in ['set-cookie','content-length']},body=r.data);r.close()
    pg.add_init_script("window.cspViolations=[];document.addEventListener('securitypolicyviolation',e=>window.cspViolations.push(e.violatedDirective))");pg.route('https://localhost/**',handle);pg.goto('https://localhost/?portal=owner')
    f=pg.locator('#secure-login-form');f.locator('[name=email]').fill('member@example.test');f.locator('[name=password]').fill('Testpassword-1234');f.locator('button[type=submit]').click();pg.locator('#secure-otp-form').wait_for();pg.locator('#secure-code').fill(re.search(r'\b\d{8}\b',fixture.sent[-1][2])[0]);pg.locator('#secure-otp-form button').click();pg.locator('.app-shell').wait_for();pg.locator('.sidebar [data-page=units]').click();pg.locator('.apartment-tabs [data-tab=plan]').click();pg.locator('#personal-plan-upload-form').wait_for();pg.get_by_role('button',name='Fenster schließen',exact=True).click();expect(pg.locator('.personal-plan-status')).to_contain_text('Vorläufige Plananzeige')
    def preview(year,name):
        pg.locator('[data-personal-plan-upload]').click();f=pg.locator('#personal-plan-upload-form');expect(f.locator('[name=unit_id] option')).to_have_count(1);f.locator('[name=year]').fill(str(year));f.locator('[name=file]').set_input_files({'name':name,'mimeType':'application/pdf','buffer':synthetic_pdf('SYNTHETIC plan '+str(year))});f.locator('button[type=submit]').click();pg.locator('#personal-plan-confirm-form').wait_for()
    def commit(replace=False):
        f=pg.locator('#personal-plan-confirm-form');f.locator('[name=confirm]').check()
        if replace:f.locator('[name=replace_confirm]').check()
        f.locator('button[type=submit]').click();expect(pg.locator('.personal-plan-status')).to_contain_text('Eigener Plan hinterlegt')
    preview(2027,'SYNTHETIC-2027-A.pdf');expect(pg.locator('#personal-plan-confirm-form [name=replace_confirm]')).to_have_count(0)
    with db() as c:assert c.execute('SELECT count(*) FROM documents').fetchone()[0]==0
    commit();expect(pg.locator('.apartment-file-row')).to_have_count(1);expect(pg.locator('.apartment-file-row')).to_contain_text('2027')
    preview(2028,'SYNTHETIC-2028.pdf');expect(pg.locator('#personal-plan-confirm-form [name=replace_confirm]')).to_have_count(0);commit();expect(pg.locator('.apartment-file-row')).to_have_count(1)
    preview(2027,'SYNTHETIC-2027-B.pdf');expect(pg.locator('.personal-plan-review')).to_contain_text('SYNTHETIC-2027-A.pdf');expect(pg.locator('#personal-plan-confirm-form [name=replace_confirm]')).to_have_count(1)
    pg.screenshot(path='artifacts/wirtschaftsplan-ersetzen-desktop.png',full_page=True);pg.set_viewport_size({'width':390,'height':844});assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth');pg.screenshot(path='artifacts/wirtschaftsplan-ersetzen-mobil.png',full_page=True);commit(True);expect(pg.locator('.apartment-file-row')).to_have_count(1);expect(pg.locator('.apartment-file-row')).to_contain_text('SYNTHETIC-2027-B.pdf');expect(pg.locator('.apartment-file-row')).not_to_contain_text('2027-A')
    with db() as c:
        assert c.execute("SELECT count(*) FROM documents WHERE category='personal_plan'").fetchone()[0]==3;assert c.execute('SELECT count(*) FROM personal_plan_revisions').fetchone()[0]==1;assert c.execute("SELECT count(*) FROM documents WHERE audience!='unit'").fetchone()[0]==0
    pg.locator('[data-personal-plan-history]').click();expect(pg.locator('.personal-plan-history')).to_contain_text('SYNTHETIC-2027-A.pdf');expect(pg.locator('.personal-plan-history')).not_to_contain_text('2028');pg.get_by_role('button',name='Fenster schließen',exact=True).click()
    pg.evaluate("mirrorYear='all';render()");expect(pg.locator('.apartment-file-row')).to_have_count(2);expect(pg.locator('.apartment-files-list')).to_contain_text('2028');expect(pg.locator('.apartment-files-list')).to_contain_text('2027-B');expect(pg.locator('.apartment-files-list')).not_to_contain_text('2027-A')
    for width in [320,390,768,1440]:
        pg.set_viewport_size({'width':width,'height':844});assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth'),width
    pg.set_viewport_size({'width':390,'height':844});pg.screenshot(path='artifacts/wirtschaftsplan-eigentuemer-mobil.png',full_page=True)
    assert len(fixture.sent)==1;assert not errors,errors;assert not pg.evaluate('window.cspViolations'),pg.evaluate('window.cspViolations');browser.close()
fixture.doCleanups();print('Personal plan browser PASS: actual owner can upload only own unit, explicit year/PDF review, provisional indication, no writes before confirmation, new years retained, same-year extra replace confirmation, one current revision per year, private archive, all-year view, 320–1440 widths, no JS/CSP errors. Synthetic PDFs only; no mail or finance mutation.')
