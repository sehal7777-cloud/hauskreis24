"""Real owner login and shared 9-building/72-unit navigation, synthetic private data."""
from pathlib import Path
from urllib.parse import urlsplit
import re
from playwright.sync_api import sync_playwright,expect
from test_owner_structure import OwnerStructureTest
fixture=OwnerStructureTest();fixture.setUp();f=fixture.f;client=f.c
Path('artifacts').mkdir(exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--no-sandbox']);pg=browser.new_page(viewport={'width':1440,'height':1000});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
    def handle(route):
        req=route.request;u=urlsplit(req.url);r=client.open(u.path+('?' + u.query if u.query else ''),method=req.method,data=req.post_data_buffer,headers={k:v for k,v in req.headers.items() if k.lower() not in ['host','cookie','content-length']},base_url='https://localhost');route.fulfill(status=r.status_code,headers={k:v for k,v in r.headers.items() if k.lower() not in ['set-cookie','content-length']},body=r.data);r.close()
    pg.add_init_script("window.cspViolations=[];document.addEventListener('securitypolicyviolation',e=>window.cspViolations.push(e.violatedDirective))");pg.route('https://localhost/**',handle);pg.goto('https://localhost/?portal=owner')
    form=pg.locator('#secure-login-form');form.locator('[name=email]').fill('member@example.test');form.locator('[name=password]').fill('Testpassword-1234');form.locator('button[type=submit]').click();pg.locator('#secure-otp-form').wait_for();pg.locator('#secure-code').fill(re.search(r'\b\d{8}\b',f.sent[-1][2])[0]);pg.locator('#secure-otp-form button').click();pg.locator('.app-shell').wait_for();pg.locator('.sidebar [data-page=units]').click()
    expect(pg.locator('#housing-building-select option')).to_have_count(9)
    houses=pg.evaluate("D.property.units.filter(u=>u.kind==='house').map(u=>({id:u.id,house:u.house}))")
    for h in houses:
        pg.locator('#housing-building-select').select_option(str(h['id']));expect(pg.locator('.apartment-select-item')).to_have_count(8)
        for button in pg.locator('.apartment-select-item').all():
            button.click();expect(pg.locator('.apartment-detail-title')).not_to_be_empty()
    foreign=fixture.ids[17];own=fixture.ids[16]
    pg.evaluate(f"unitSelection={foreign};mirrorTab='overview';mirrorYear='all';render()")
    expect(pg.locator('.housing-financial-note')).to_contain_text('PRIVATE-FINANCE-17')
    expect(pg.locator('.apartment-detail a[href*=report]')).to_have_count(1)
    for tab in ['documents','records','statements']:
        pg.locator('.apartment-tabs [data-tab='+tab+']').click();expect(pg.locator('.apartment-detail-title')).to_contain_text('Wohnung 17')
    assert 'PRIVATE-FINANCE-17' in pg.evaluate('JSON.stringify(D)');assert 'PRIVATE-COMPARE-17' not in pg.evaluate('JSON.stringify(D)')
    for width in [320,390,768,1440]:
        pg.set_viewport_size({'width':width,'height':844});assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth'),width
    pg.set_viewport_size({'width':390,'height':844});pg.locator('.apartment-selector').scroll_into_view_if_needed();pg.screenshot(path='artifacts/eigentuemer-alle-gebaeude-mobil.png')
    pg.locator('.apartment-tabs [data-tab=plan]').click();expect(pg.locator('#personal-plan-upload-form')).to_be_visible();expect(pg.locator('#personal-plan-upload-form [name=unit_id] option')).to_have_count(1);expect(pg.locator('#personal-plan-upload-form [name=unit_id]')).to_have_value(str(own));pg.get_by_role('button',name='Fenster schließen',exact=True).click()
    pg.evaluate(f"unitSelection={own};mirrorTab='overview';mirrorYear='all';render()");expect(pg.locator('.housing-financial-note')).to_contain_text('PRIVATE-FINANCE-16')
    from test_secure_access import db
    with db() as c:c.execute('UPDATE property_units SET owner_id=NULL')
    pg.evaluate('refresh()');expect(pg.locator('#housing-building-select option')).to_have_count(9);expect(pg.locator('.apartment-select-item')).to_have_count(8);expect(pg.locator('.housing-financial-note')).to_contain_text('PRIVATE-FINANCE-16');assert pg.evaluate('D.property.financials.length')==2
    assert not errors,errors;assert not pg.evaluate('window.cspViolations'),pg.evaluate('window.cspViolations');browser.close()
f.doCleanups()
print('Owner structure browser PASS: real member password+OTP, all 9 buildings and 72 units selectable; all-unit actuals and reports shared, personal plan values private; plan tab opens own upload, no-assignment owner also sees 9/72 and actuals; 320–1440 widths, no JS/CSP errors. Synthetic only.')
