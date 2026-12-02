"""Synthetic browser regression: actual MediaRecorder, calculator, calendar, search and edge gesture."""
from pathlib import Path
from urllib.parse import urlsplit
import re
from playwright.sync_api import sync_playwright,expect
from test_secure_access import SecureAccessTest,db
from test_support import synthetic_pdf
fixture=SecureAccessTest();fixture.setUp();client=fixture.c;Path('artifacts').mkdir(exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--no-sandbox','--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream'])
    context=browser.new_context(viewport={'width':1440,'height':1000},permissions=['microphone'],has_touch=True)
    pg=context.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
    def handle(route):
        req=route.request;url=urlsplit(req.url);headers={k:v for k,v in req.headers.items() if k.lower() not in ['host','cookie','content-length']}
        r=client.open(url.path+('?' + url.query if url.query else ''),method=req.method,data=req.post_data_buffer,headers=headers,base_url='https://localhost')
        route.fulfill(status=r.status_code,headers={k:v for k,v in r.headers.items() if k.lower() not in ['set-cookie','content-length']},body=r.data);r.close()
    pg.add_init_script("window.cspViolations=[];document.addEventListener('securitypolicyviolation',e=>window.cspViolations.push(e.violatedDirective))")
    pg.route('https://localhost/**',handle);pg.goto('https://localhost/?portal=admin')
    f=pg.locator('#secure-login-form');f.wait_for();f.locator('[name=email]').fill('admin@example.test');f.locator('[name=password]').fill('Testpassword-1234');f.locator('button[type=submit]').click();pg.locator('#secure-otp-form').wait_for();pg.locator('#secure-code').fill(re.search(r'\b\d{8}\b',fixture.sent[-1][2])[0]);pg.locator('#secure-otp-form button').click();pg.locator('.app-shell').wait_for()
    # Snapshot/calendar data is address-verified, not inferred from recurrence.
    expect(pg.locator('.waste-next small').first).not_to_have_text('—');pg.locator('[data-waste-open]').first.click();pg.locator('#waste-address').select_option(label='Friedrichstr. 22');pg.locator('#waste-month').fill('2027-01');expect(pg.locator('#waste-month-events')).to_contain_text('12.01.');expect(pg.locator('#waste-month-events')).to_contain_text('Friedrichstr. 22');pg.locator('#toasts').evaluate('e=>e.replaceChildren()');pg.screenshot(path='artifacts/premium-abfallkalender-desktop.png',full_page=True);pg.get_by_role('button',name='Fenster schließen',exact=True).click()
    pg.locator('.calculator-drop summary').click();pg.locator('#premium-calc-input').fill('(26970,64 + 51910,57) / 2');pg.locator('#premium-calc-input').press('Enter');expect(pg.locator('#premium-calc-result')).to_have_text('39.440,605');pg.locator('#premium-calc-input').fill('1/0');pg.locator('#premium-calc-input').press('Enter');expect(pg.locator('#premium-calc-result')).to_contain_text('null');assert pg.evaluate("premiumCalculate('200 × 10%')")=='20';pg.locator('.calculator-drop summary').click()
    csrf=pg.evaluate('S.csrf')
    for name,year in [('SYNTHETIC Hausmeister Rechnung.pdf','2025'),('SYNTHETIC Protokoll.pdf','2024')]:
        import io
        r=client.post('/api/documents',data={'file':(io.BytesIO(synthetic_pdf()),name),'audience':'all','document_year':year,'privacy_checked':'on'},headers={'X-CSRF-Token':csrf},base_url='https://localhost');assert r.status_code==200,r.json
    pg.evaluate('refresh()');pg.locator('[data-page=documents]').first.click();pg.locator('#premium-document-search').fill('hausmeister 2025');expect(pg.locator('.premium-document-row')).to_have_count(1);assert pg.locator('#premium-document-search').evaluate('e=>e===document.activeElement');pg.locator('#premium-document-year').select_option('2024');expect(pg.locator('.premium-document-row')).to_have_count(0);pg.locator('#premium-document-year').select_option('all');pg.locator('#premium-document-search').fill('');expect(pg.locator('.premium-document-row')).to_have_count(2);pg.screenshot(path='artifacts/premium-dokumente-desktop.png',full_page=True)
    pg.locator('[data-page=access]').first.click();pg.locator('[data-bulk-preview]').click();expect(pg.locator('#premium-bulk-form')).to_be_visible();expect(pg.locator('#premium-bulk-form input[type=checkbox]')).to_have_count(2);pg.get_by_role('button',name='Fenster schließen',exact=True).click()
    topic=client.post('/api/topics',json={'title':'SYNTHETIC Gemeinsam im Gespräch','body':'SYNTHETIC Nachricht für Browserprüfung'},headers={'X-CSRF-Token':csrf},base_url='https://localhost').json['id']
    pg.evaluate('refresh()');pg.locator('[data-page=discussions]').first.click();pg.locator(f'.chat-thread-open[data-id="{topic}"]').click();expect(pg.locator('[data-voice-record]')).to_be_visible();assert pg.locator('.topic-chat-title').count()==0
    pg.locator('[data-emoji-toggle]').click();pg.locator('[data-emoji="👍"]').click();expect(pg.locator('#chat-message')).to_have_value('👍');pg.locator('[data-emoji-toggle]').click();pg.locator('#chat-message').fill('SYNTHETIC mit Emoji 👍');pg.locator('.chat-send-button').click();expect(pg.locator('.chat-bubble').last).to_contain_text('SYNTHETIC mit Emoji 👍')
    # Fake device supplies real encoded audio using the real browser MediaRecorder.
    pg.locator('[data-voice-record]').click();pg.locator('[data-voice-stop]').wait_for();pg.wait_for_function('()=>voiceRecorder?.state === "recording"');pg.wait_for_timeout(1100);pg.locator('[data-voice-stop]').click();pg.locator('#voice-draft audio').wait_for();assert pg.evaluate('voiceState.blob.size')>128;assert pg.evaluate('voiceStream === null');pg.locator('[data-voice-send]').click();pg.locator('.chat-bubble audio').wait_for();expect(pg.locator('#voice-draft')).to_be_empty();pg.locator('.chat-bubble audio').evaluate('e=>{e.load();e.play().catch(()=>{})}');pg.wait_for_function('()=>document.querySelector(".chat-bubble audio").readyState >= 2');assert pg.locator('.chat-bubble audio').evaluate('e=>!e.error');pg.locator('.chat-bubble audio').evaluate('e=>window.syntheticPreservedAudio=e');pg.locator('#chat-message').fill('SYNTHETIC während Audiowiedergabe');pg.locator('.chat-send-button').click();expect(pg.locator('.chat-bubble').last).to_contain_text('während Audiowiedergabe');assert pg.evaluate('window.syntheticPreservedAudio===document.querySelector(".chat-bubble audio")');pg.screenshot(path='artifacts/premium-chat-desktop.png',full_page=True)
    # Navigating away cancels recording and releases the microphone; nothing sent.
    pg.locator('[data-voice-record]').click();pg.locator('[data-voice-stop]').wait_for();pg.locator('[data-page=documents]').first.click();assert pg.evaluate('voiceStream===null && voiceState===null')
    # SVG values render in a final foreground layer with opaque white halo.
    value=pg.evaluate('''()=>comparisonChart({view:'years',kind:'actual',metric_label:'Hausmeister',rows:[{year:2024,label:'2024',complete:true,value_cents:2697064},{year:2025,label:'2025',complete:true,value_cents:5191057}]})''');assert 'paint-order="stroke fill"' in value;assert value.rfind('paint-order="stroke fill"')>value.rfind('class="xy-data-point"')
    for width in [320,390,768,1440]:
        pg.set_viewport_size({'width':width,'height':900});pg.locator('[data-page=documents]').first.evaluate('e=>e.click()');assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth'),('documents',width)
        pg.locator('.chat-shortcut').click()
        if not pg.locator('#chat-message').count():pg.locator(f'.chat-thread-open[data-id="{topic}"]').click()
        assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth'),('chat',width)
        assert pg.locator('#chat-message').evaluate('e=>parseFloat(getComputedStyle(e).fontSize)')>=16
        box=pg.locator('.chat-shortcut').bounding_box();assert box['x']>=0 and box['x']+box['width']<=width,(width,box)
    pg.set_viewport_size({'width':390,'height':844});pg.locator('#toasts').evaluate('e=>e.replaceChildren()');pg.screenshot(path='artifacts/premium-chat-mobil.png',full_page=True)
    pg.locator('[data-waste-open]').first.click();pg.locator('#waste-address').select_option(label='Dresdener Str. 12');assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth');pg.screenshot(path='artifacts/premium-abfallkalender-mobil.png',full_page=True);pg.get_by_role('button',name='Fenster schließen',exact=True).click()
    # Left-edge gesture; existing scrim/close semantics retained.
    pg.evaluate('''()=>{document.body.dispatchEvent(new TouchEvent('touchstart',{bubbles:true,touches:[new Touch({identifier:1,target:document.body,clientX:6,clientY:250})]}));document.body.dispatchEvent(new TouchEvent('touchend',{bubbles:true,changedTouches:[new Touch({identifier:1,target:document.body,clientX:110,clientY:253})]}))}''');expect(pg.locator('.sidebar')).to_have_class(re.compile('open'));pg.locator('[data-ui-close-menu]').first.click();assert not pg.locator('.sidebar').evaluate('e=>e.classList.contains("open")')
    assert not errors,errors;assert not pg.evaluate('window.cspViolations'),pg.evaluate('window.cspViolations');browser.close()
fixture.doCleanups();print('Premium refinement browser PASS: actual microphone recording/preview/send/playback, cancellation/release, emoji, compact chat 320–1440, functional document metadata search and filters/focus, bulk confirmation, safe calculator, address calendar, label halo/final layer, left-edge menu, no JS/CSP errors. Synthetic data only.')
