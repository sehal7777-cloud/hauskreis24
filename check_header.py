"""Synthetic real-browser check of requested header and shared-book corrections."""
from pathlib import Path
from urllib.parse import urlsplit
import re
from playwright.sync_api import sync_playwright,expect
from test_secure_access import SecureAccessTest,db,now
fixture=SecureAccessTest();fixture.setUp();client=fixture.c;Path('artifacts').mkdir(exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--no-sandbox']);pg=browser.new_page(viewport={'width':1440,'height':1000});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
    def handle(route):
        req=route.request;u=urlsplit(req.url);r=client.open(u.path+('?' + u.query if u.query else ''),method=req.method,data=req.post_data_buffer,headers={k:v for k,v in req.headers.items() if k.lower() not in ['host','cookie','content-length']},base_url='https://localhost');route.fulfill(status=r.status_code,headers={k:v for k,v in r.headers.items() if k.lower() not in ['set-cookie','content-length']},body=r.data);r.close()
    pg.add_init_script("window.cspViolations=[];document.addEventListener('securitypolicyviolation',e=>window.cspViolations.push(e.violatedDirective))");pg.route('https://localhost/**',handle);pg.goto('https://localhost/?portal=admin')
    f=pg.locator('#secure-login-form');f.locator('[name=email]').fill('admin@example.test');f.locator('[name=password]').fill('Testpassword-1234');f.locator('button[type=submit]').click();pg.locator('#secure-otp-form').wait_for();pg.locator('#secure-code').fill(re.search(r'\b\d{8}\b',fixture.sent[-1][2])[0]);pg.locator('#secure-otp-form button').click();pg.locator('.app-shell').wait_for()
    expect(pg.locator('[data-waste-open]')).to_have_count(1);expect(pg.locator('.waste-next small')).not_to_have_text('—');assert pg.evaluate("(()=>{const d=new Date().toLocaleDateString('sv-SE',{timeZone:'Europe/Berlin'});return document.querySelector('[data-waste-open]').dataset.wasteOpen===wasteEvents().find(e=>e.date>=d&&!e.type.includes('4-')).date})()")
    expect(pg.locator('.calculator-drop')).to_have_count(1);pg.locator('.calculator-drop summary').click();expect(pg.locator('#premium-calc-result')).to_be_empty();pg.locator('[data-calc-key="7"]').click();pg.locator('[data-calc-key="×"]').click();pg.locator('[data-calc-key="8"]').click();pg.locator('[data-calc-key="="]').click();expect(pg.locator('#premium-calc-result')).to_have_text('56');assert not pg.locator('#premium-calc-input').evaluate('e=>e===document.activeElement');pg.screenshot(path='artifacts/kopfleiste-rechner-desktop.png',full_page=True);pg.locator('[data-calc-close]').click();expect(pg.locator('.calculator-drop')).not_to_have_attribute('open','')
    pg.locator('.calculator-drop summary').click();pg.locator('.breadcrumbs strong').click();expect(pg.locator('.calculator-drop')).not_to_have_attribute('open','')
    # Publish a message from a different synthetic user, then poll as the logged-in admin.
    with db() as c:
        member=c.execute("SELECT id FROM users WHERE email='member@example.test'").fetchone()[0]
        tid=c.execute('INSERT INTO topics(title,body,user_id,created) VALUES(?,?,?,?)',('SYNTHETIC Austausch','SYNTHETIC neue Nachricht',member,now())).lastrowid
    pg.wait_for_function('()=>!headerPollBusy');pg.evaluate('headerPoll(true)');expect(pg.locator('.chat-unread-count')).to_have_text('1')
    pg.locator('[data-page=documents]').first.click();pg.locator('.chat-shortcut').click();pg.locator(f'[data-act=topic][data-id="{tid}"]').click();expect(pg.locator('#chat-compose')).to_be_visible();expect(pg.locator('.chat-unread-count')).to_have_count(0)
    pg.locator('.calculator-drop summary').click();pg.keyboard.press('Escape');assert pg.evaluate('page')=='discussions';expect(pg.locator('.calculator-drop')).not_to_have_attribute('open','')
    pg.evaluate("modal('SYNTHETIC Dialog','SYNTHETIC Inhalt')");pg.keyboard.press('Escape');assert pg.evaluate('page')=='discussions';expect(pg.locator('#modal-root .modal')).to_have_count(0)
    pg.locator('#chat-message').fill('SYNTHETIC Entwurf bleibt erhalten');pg.locator('.chat-shortcut').click();assert pg.evaluate('page')=='documents';pg.locator('.chat-shortcut').click();expect(pg.locator('#chat-message')).to_have_value('SYNTHETIC Entwurf bleibt erhalten');pg.locator('[data-exchange-close]').click();assert pg.evaluate('page')=='documents'
    pg.locator('.chat-shortcut').click();pg.locator('.breadcrumbs strong').click();assert pg.evaluate('page')=='documents';pg.locator('.chat-shortcut').click();pg.keyboard.press('Escape');assert pg.evaluate('page')=='documents'
    with db() as c:c.execute('INSERT INTO comments(topic_id,body,user_id,created) VALUES(?,?,?,?)',(tid,'SYNTHETIC noch eine Nachricht',member,now()))
    pg.wait_for_function('()=>!headerPollBusy');pg.evaluate('headerPoll(true)');expect(pg.locator('.chat-unread-count')).to_have_text('1');pg.screenshot(path='artifacts/kopfleiste-ungelesen-desktop.png',full_page=True)
    # Book is immediately open to approved owners; no sharing switch or extra enable step.
    pg.locator('.sidebar [data-page=mail]').click();expect(pg.locator('.mailbox-shared-open')).to_contain_text('Für alle freigeschalteten Eigentümer offen');expect(pg.locator('#mailbox-sharing-form')).to_have_count(0)
    for width in [320,390,768,1440]:
        pg.set_viewport_size({'width':width,'height':844});assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth'),width
        assert pg.evaluate("(()=>{const b=document.querySelector('.breadcrumbs').getBoundingClientRect(),a=document.querySelector('.top-actions').getBoundingClientRect();return Math.abs((b.top+b.bottom)/2-(a.top+a.bottom)/2)<2&&b.right<=a.left+1})()"),('Header wraps or overlaps',width)
        pg.evaluate('window.scrollTo(0,document.documentElement.scrollHeight)');pg.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
        assert pg.evaluate("scrollY>0&&Math.abs(document.querySelector('.topbar').getBoundingClientRect().top)<1&&getComputedStyle(document.querySelector('.topbar')).position==='sticky'"),('Header not pinned',width)
        expect(pg.locator('.chat-shortcut')).to_be_in_viewport();expect(pg.locator('[data-waste-open]')).to_be_in_viewport();expect(pg.locator('.calculator-drop summary')).to_be_in_viewport()
        pg.locator('.calculator-drop summary').click();expect(pg.locator('[data-calc-close]')).to_be_visible();rect=pg.locator('.calculator-panel').bounding_box();assert rect['x']>=0 and rect['x']+rect['width']<=width+1,rect
        assert rect['y']+rect['height']<=844,rect
        if width==390:pg.screenshot(path='artifacts/kopfleiste-angeheftet-mobil.png')
        pg.locator('[data-calc-close]').click();pg.evaluate('window.scrollTo(0,0)')
    for width in [320,390,768,1440]:
        pg.set_viewport_size({'width':width,'height':844});pg.locator('.chat-shortcut').click();expect(pg.locator('[data-exchange-close]')).to_be_visible()
        assert pg.evaluate("(()=>{const b=document.querySelector('.breadcrumbs').getBoundingClientRect(),a=document.querySelector('.top-actions').getBoundingClientRect();return Math.abs((b.top+b.bottom)/2-(a.top+a.bottom)/2)<2&&b.right<=a.left+1})()"),('Exchange header wraps or overlaps',width)
        assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth'),width
        if width==390:pg.screenshot(path='artifacts/kopfzeile-eine-zeile-austausch-mobil.png',full_page=True)
        pg.locator('[data-exchange-close]').click()
    pg.set_viewport_size({'width':390,'height':844});pg.screenshot(path='artifacts/kopfzeile-eine-zeile-mobil.png',full_page=True);pg.locator('.chat-shortcut').click();expect(pg.locator('[data-exchange-close]')).to_be_visible();assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth');pg.locator('[data-exchange-close]').click();assert pg.evaluate('page')=='mail'
    assert not errors,errors;assert not pg.evaluate('window.cspViolations'),pg.evaluate('window.cspViolations');browser.close()
fixture.doCleanups();print('Header browser PASS: exactly one next-waste icon; single larger top calculator, blank idle display, touch keys without input focus, close X/outside; exchange toggle/X/header/Escape restores prior page and drafts; green real unread number clears on viewed conversation; shared book has no enable gate; 320/390/768/1440 widths; sticky header remains at viewport top while scrolling at every tested width, controls usable while scrolled; no JS/CSP errors. Synthetic only.')
