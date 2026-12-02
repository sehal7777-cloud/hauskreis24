"""Owner simple poll creation and voting with real secure login and mocked mail."""
from pathlib import Path
from urllib.parse import urlsplit
import re
from playwright.sync_api import sync_playwright,expect
from test_owner_polls import OwnerPollTest
f=OwnerPollTest();f.setUp();client=f.c;Path('artifacts').mkdir(exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--no-sandbox']);pg=browser.new_page(viewport={'width':1440,'height':1000});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
    def handle(route):
        req=route.request;u=urlsplit(req.url);r=client.open(u.path+('?' + u.query if u.query else ''),method=req.method,data=req.post_data_buffer,headers={k:v for k,v in req.headers.items() if k.lower() not in ['host','cookie','content-length']},base_url='https://localhost');route.fulfill(status=r.status_code,headers={k:v for k,v in r.headers.items() if k.lower() not in ['set-cookie','content-length']},body=r.data);r.close()
    pg.add_init_script("window.cspViolations=[];document.addEventListener('securitypolicyviolation',e=>window.cspViolations.push(e.violatedDirective))");pg.route('https://localhost/**',handle);pg.goto('https://localhost/?portal=owner')
    def login(email,portal='owner'):
        if pg.locator('.app-shell').count():pg.evaluate("(async()=>{await api('logout',{});closeModal();authMode='login';await refresh()})()")
        form=pg.locator('#secure-login-form');form.wait_for();pg.evaluate(f"portalKind='{portal}';renderAuth()")
        form=pg.locator('#secure-login-form');form.locator('[name=email]').fill(email);form.locator('[name=password]').fill('Testpassword-1234');form.locator('button[type=submit]').click();pg.locator('#secure-otp-form').wait_for();pg.locator('#secure-code').fill(re.search(r'\b\d{8}\b',f.sent[-1][2])[0]);pg.locator('#secure-otp-form button').click();pg.locator('.app-shell').wait_for();pg.evaluate("page='polls';render()")
    login('member@example.test');pg.locator('[data-act=new-poll]').click();form=pg.locator('#poll-form');expect(form.locator('#poll-kind')).to_have_count(0);expect(form.locator('[name=register_note]')).to_have_count(0);expect(form.locator('[name=title]')).to_be_visible();expect(form.locator('[name=body]')).not_to_have_attribute('required','');expect(pg.locator('#modal-root')).to_contain_text('Eine Antwort je Eigentümerpartei')
    for width in [320,390,768,1440]:
        pg.set_viewport_size({'width':width,'height':844});expect(pg.locator('button[form=poll-form]')).to_be_in_viewport();assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth');assert pg.locator('button[form=poll-form]').evaluate('e=>e.scrollWidth<=e.clientWidth+1');a=pg.locator('button[form=poll-form]').bounding_box();b=pg.locator('#modal-root .modal-body').bounding_box();assert b['y']+b['height']<=a['y']+1
    pg.set_viewport_size({'width':390,'height':844});pg.screenshot(path='artifacts/einfache-abstimmung-eigentuemer-mobil.png')
    pg.set_viewport_size({'width':1440,'height':1000});pg.screenshot(path='artifacts/einfache-abstimmung-eigentuemer-desktop.png');form.locator('[name=title]').fill('SYNTHETIC Fahrradständer-Angebote einholen?');pg.locator('button[form=poll-form]').click();expect(pg.locator('#modal-root .modal')).to_have_count(0);expect(pg.locator('.poll-card')).to_have_count(1);pid=pg.evaluate('D.polls[0].id');assert pg.evaluate('D.verified')==0;assert pg.evaluate('S.user.can_vote')==0
    pg.locator('.poll-card [data-act=poll]').click();expect(pg.locator('#vote-form')).to_be_visible();expect(pg.locator('#vote-form')).to_contain_text('unverbindliche Antwort');pg.locator('#vote-form [value=yes]').check();pg.locator('#vote-form [name=confirm]').check();pg.locator('#vote-form button').click();expect(pg.locator('#modal-root')).to_contain_text('Deine Stimme „Ja“');expect(pg.locator('[data-act=close-poll]')).to_have_count(1)
    login('invite@example.test');expect(pg.locator('[data-act=new-poll]')).to_have_count(1);pg.locator('.poll-card [data-act=poll]').click();expect(pg.locator('[data-act=close-poll]')).to_have_count(1);pg.locator('#vote-form [value=no]').check();pg.locator('#vote-form [name=confirm]').check();pg.locator('#vote-form button').click();expect(pg.locator('#modal-root')).to_contain_text('2 von 2 Eigentümerparteien')
    login('member@example.test');pg.locator('.poll-card [data-act=poll]').click();pg.once('dialog',lambda d:d.accept());pg.locator('[data-act=close-poll]').click();expect(pg.locator('#modal-root')).to_contain_text('Abgeschlossen')
    login('admin@example.test','admin');pg.locator('[data-act=new-poll]').click();pg.locator('[data-act=new-formal-poll]').click();expect(pg.locator('#poll-kind')).to_have_value('formal');expect(pg.locator('#formal-fields')).to_be_visible()
    pg.evaluate('closeModal()');pg.locator('.poll-card [data-act=poll]').click();pg.locator('[data-act=delete-poll]').click();expect(pg.locator('#poll-delete-form')).to_contain_text('im nur für Admins sichtbaren Archiv');pg.locator('#poll-delete-form [name=reason]').fill('SYNTHETIC doppelte Frage');pg.locator('#poll-delete-form [name=confirm]').check()
    for width in [320,390,768,1440]:
        pg.set_viewport_size({'width':width,'height':844});assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth');pg.locator('#poll-delete-form button[type=submit]').scroll_into_view_if_needed();expect(pg.locator('#poll-delete-form button[type=submit]')).to_be_in_viewport()
    pg.locator('#poll-delete-form button[type=submit]').click();expect(pg.locator('.poll-card')).to_have_count(0);pg.locator('[data-act=deleted-polls]').click();expect(pg.locator('#modal-root')).to_contain_text('SYNTHETIC doppelte Frage');expect(pg.locator('#modal-root a[href$="/report"]')).to_have_count(1);pg.evaluate('closeModal()')
    login('member@example.test');expect(pg.locator('.poll-card,[data-act=deleted-polls],[data-act=delete-poll]')).to_have_count(0)
    assert not errors,errors;assert not pg.evaluate('window.cspViolations'),pg.evaluate('window.cspViolations');browser.close()
f.doCleanups()
print('Owner polls browser PASS: member creates simple question with optional description, fixed visible submit at 320–1440, zero formal rights needed, two parties vote once, creator closes, owner content closure allowed, formal workflow separate with unchanged legal checks; admin deletes voted closed owner poll with reason/confirmation, archive report remains admin-only and ordinary lists hide it; no JS/CSP errors. Synthetic only, no real mail.')
