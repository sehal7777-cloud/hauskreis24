"""Drei Eingänge, eingeschränkte Verwaltung, Jahresabgleich und echter Themenchat. Synthetisch."""
from pathlib import Path
from urllib.parse import urlsplit
import re
from playwright.sync_api import sync_playwright,expect
from test_secure_access import SecureAccessTest,db,now
from test_support import synthetic_pdf
fixture=SecureAccessTest();fixture.setUp();client=fixture.c;Path('artifacts').mkdir(exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--no-sandbox']);pg=browser.new_page(viewport={'width':1440,'height':1000},has_touch=True);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
    def handle(route):
        req=route.request;url=urlsplit(req.url);headers={k:v for k,v in req.headers.items() if k.lower() not in ['host','cookie','content-length']}
        r=client.open(url.path+('?' + url.query if url.query else ''),method=req.method,data=req.post_data_buffer,headers=headers,base_url='https://localhost')
        route.fulfill(status=r.status_code,headers={k:v for k,v in r.headers.items() if k.lower() not in ['set-cookie','content-length']},body=r.data);r.close()
    pg.add_init_script("window.cspViolations=[];document.addEventListener('securitypolicyviolation',e=>window.cspViolations.push(e.violatedDirective))");pg.route('https://localhost/**',handle)
    def login(email,portal):
        pg.goto('https://localhost/?portal='+portal);pg.locator('#secure-login-form').wait_for();pg.locator('#secure-login-form [name=email]').fill(email);pg.locator('#secure-login-form [name=password]').fill('Testpassword-1234');pg.locator('#secure-login-form button[type=submit]').click();pg.locator('#secure-otp-form').wait_for();code=re.search(r'\b\d{8}\b',fixture.sent[-1][2])[0];pg.locator('#secure-code').fill(code);pg.locator('#secure-otp-form button').click();pg.locator('.app-shell').wait_for()
    def logout():
        csrf=pg.evaluate('S.csrf');client.post('/api/logout',json={},headers={'X-CSRF-Token':csrf},base_url='https://localhost');pg.goto('https://localhost/');pg.locator('#secure-login-form').wait_for()
    pg.goto('https://localhost/');pg.locator('#secure-login-form').wait_for();pg.screenshot(path='artifacts/premium-eigentuemer-login-desktop.png')
    for portal in ['owner','management','admin']:
        pg.locator(f'[data-portal={portal}]').click();assert pg.locator('[name=portal]').input_value()==portal
        pg.locator('#portal-password').fill('not-a-real-password');pg.locator('[data-password-toggle]').click();assert pg.locator('#portal-password').get_attribute('type')=='text';pg.locator('[data-password-toggle]').click()
        for width in [320,390,768,1440]:
            pg.set_viewport_size({'width':width,'height':900});assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth'),(portal,width)
            assert pg.locator('#secure-login-form button[type=submit]').is_visible()
        pg.set_viewport_size({'width':390,'height':844});pg.screenshot(path=f'artifacts/premium-login-{portal}-mobil.png')
    pg.locator('[data-portal=owner]').click();pg.get_by_role('button',name='Eigentümerzugang aktivieren',exact=True).click();pg.locator('#secure-register-form').wait_for();assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth');pg.get_by_role('button',name='Zur Anmeldung',exact=True).click();pg.get_by_role('button',name='Einmalcode ohne E-Mail einlösen',exact=True).click();pg.locator('#secure-offline-form').wait_for();assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth')
    # Hausverwaltung hat keine allgemeine Navigation und kann nur PDF-Rechnungen einreichen.
    pg.set_viewport_size({'width':1440,'height':1000});login('management@example.test','management');assert pg.locator('.manager-shell').count()==1;assert pg.locator('.sidebar,[data-page=discussions],[data-page=polls],[data-doc-delete],[data-doc-edit]').count()==0
    pg.locator('[data-manager-upload]').click();form=pg.locator('#manager-invoice-form');form.locator('[name=file]').set_input_files({'name':'SYNTHETIC-Rechnung.pdf','mimeType':'application/pdf','buffer':synthetic_pdf()});form.locator('[name=document_year]').fill('2025');form.locator('[name=invoice_total]').fill('125,00');form.locator('[name=supplier]').fill('SYNTHETIC Handwerk');form.locator('[name=invoice_reference]').fill('SYN-001');form.locator('[name=privacy_checked]').check();form.locator('button[type=submit]').click();pg.locator('.invoice-card').wait_for();expect(pg.locator('.invoice-card')).to_contain_text('Prüfung offen');assert pg.locator('[data-invoice-check]').count()==0
    assert client.get('/api/evidence',base_url='https://localhost').status_code==403
    pg.locator('#toasts').evaluate('e=>e.replaceChildren()');pg.screenshot(path='artifacts/premium-verwaltung-desktop.png',full_page=True);pg.set_viewport_size({'width':390,'height':844});assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth');pg.screenshot(path='artifacts/premium-verwaltung-mobil.png',full_page=True)
    pg.locator('[data-apartment-file]').click();pg.locator('.document-canvas-pages canvas').wait_for();pg.get_by_role('button',name='Fenster schließen',exact=True).click();logout()
    # Administration ordnet eine Rechnung einer echten Jahreskostenposition zu, ohne Finanzmutation.
    pg.set_viewport_size({'width':1440,'height':1000});login('admin@example.test','admin');pg.locator('[data-page=documents]').first.click();pg.locator('[data-invoice-tab=invoices]').click();pg.locator('[data-invoice-check]').click();pg.locator('#invoice-check-form').wait_for();pg.locator('#invoice-check-metric').select_option('repairs');pg.locator('#invoice-check-form [name=note]').fill('SYNTHETIC Entwurf bleibt erhalten.');pg.locator('[data-invoice-original]').click();pg.locator('.document-canvas-pages canvas').wait_for();pg.get_by_role('button',name='Zurück zur Rechnungsprüfung',exact=True).click();expect(pg.locator('#invoice-check-form [name=note]')).to_have_value('SYNTHETIC Entwurf bleibt erhalten.');expect(pg.locator('#invoice-check-metric')).to_have_value('repairs');pg.locator('#invoice-check-form [name=note]').fill('SYNTHETIC: Original und Jahresposition tatsächlich geprüft.');pg.locator('#invoice-check-form [name=human_checked]').check();pg.locator('#toasts').evaluate('e=>e.replaceChildren()');pg.screenshot(path='artifacts/premium-rechnungsabgleich-desktop.png');pg.locator('#invoice-check-form button[type=submit]').click();expect(pg.locator('.invoice-status')).to_have_text('Manuell zugeordnet');pg.locator('.invoice-coverage summary').click();expect(pg.locator('.invoice-coverage')).to_contain_text('125,00')
    with db() as c:assert c.execute("SELECT count(*) FROM property_comparison_values WHERE scope='weg'").fetchone()[0]==0
    # Neues Thema: alle Eigentümer können schreiben. Kein Veröffentlichen-Formular.
    pg.locator('[data-page=discussions]').first.click();pg.locator('[data-act=new-topic]').first.click();pg.locator('#topic-form [name=title]').fill('Synthetischer Austausch');pg.locator('#topic-form [name=body]').fill('Ein Thema für die synthetische Gemeinschaft.');pg.locator('#topic-form button[type=submit]').click();pg.locator('#chat-compose').wait_for();tid=pg.locator('#chat-compose').get_attribute('data-id');assert pg.locator('.modal').count()==0;assert pg.locator('.topic-chat-sidebar').is_visible();assert pg.locator('#chat-compose button[type=submit] svg').count()==1;assert pg.locator('#chat-compose button[type=submit]').inner_text()=='';assert 'veröffentlichen' not in pg.locator('.topic-chat-workspace').inner_text();logout()
    login('member@example.test','owner');pg.locator('[data-page=discussions]').first.click();pg.locator(f'[data-act=topic][data-id="{tid}"]').click();pg.locator('#chat-message').fill('Mein Entwurf: schöne Grüße.');pg.evaluate('window.composer=document.querySelector("#chat-message")')
    with db() as c:c.execute('INSERT INTO comments(topic_id,body,user_id,created) VALUES(?,?,1,?)',(int(tid),'Neue synthetische Nachricht während des Schreibens.',now()))
    pg.evaluate('chatSync('+tid+')');expect(pg.locator('.chat-message')).to_have_count(2);assert pg.evaluate('window.composer===document.querySelector("#chat-message")');assert pg.locator('#chat-message').input_value()=='Mein Entwurf: schöne Grüße.'
    pg.locator('.chat-send-button').click();expect(pg.locator('.chat-message')).to_have_count(3);assert pg.locator('#chat-message').input_value()=='';assert pg.locator('[data-chat-delete]').count()==0
    assert pg.locator('.chat-message').nth(0).get_attribute('style')!=pg.locator('.chat-message').nth(2).get_attribute('style');pg.locator('#toasts').evaluate('e=>e.replaceChildren()');pg.screenshot(path='artifacts/premium-themenchat-desktop.png',full_page=True)
    for width in [320,390,768,1440]:
        pg.set_viewport_size({'width':width,'height':900});assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth'),width
        assert pg.locator('.chat-send-button').is_visible()
    pg.set_viewport_size({'width':390,'height':844});assert not pg.locator('.topic-chat-sidebar').is_visible();pg.locator('#chat-message').fill('Entwurf bleibt beim Themenwechsel');pg.evaluate('window.scrollTo(0,0)');pg.screenshot(path='artifacts/premium-themenchat-mobil.png');pg.locator('[data-chat-back]').click();assert pg.locator('.topic-chat-sidebar').is_visible();pg.locator(f'[data-act=topic][data-id="{tid}"]').click();expect(pg.locator('#chat-message')).to_have_value('Entwurf bleibt beim Themenwechsel')
    # Neue Themen erscheinen durch den schlanken Poll, ohne den Editor auszutauschen.
    pg.evaluate('window.stableComposer=document.querySelector("#chat-message")')
    with db() as c:newtid=c.execute('INSERT INTO topics(title,body,user_id,created) VALUES(?,?,1,?)',('Synthetisches Nachbarthema','Reiner Testinhalt',now())).lastrowid
    pg.locator(f'[data-act=topic][data-id="{newtid}"]').wait_for(state='attached',timeout=15000)
    assert pg.evaluate('window.stableComposer===document.querySelector("#chat-message")');expect(pg.locator('#chat-message')).to_have_value('Entwurf bleibt beim Themenwechsel')
    # Eigentümer können Originale und Prüfvermerk lesen, nicht bearbeiten.
    pg.evaluate('page="documents";invoiceTab="invoices";render()');pg.locator('[data-invoice-check]').click();assert pg.locator('#invoice-check-form').count()==1;expect(pg.locator('#invoice-check-form [name=note]')).to_have_value('SYNTHETIC: Original und Jahresposition tatsächlich geprüft.');pg.get_by_role('button',name='Fenster schließen',exact=True).click()
    assert not pg.evaluate('window.cspViolations'),pg.evaluate('window.cspViolations');assert not errors,errors;browser.close()
fixture.doCleanups()
print('Premium-Browsercheck bestanden: drei konsistente Eingänge inkl. OTP/Aktivierung/Offline, Passwortanzeige, PDF-only-Verwaltung ohne Fremdrechte, Dokumenteingang, manueller Jahresabgleich ohne Kostenmutation, lesender Eigentümerzugang, WhatsApp-artiger Themenchat mit reinem Senden-Symbol, stabilen Entwürfen/Farben und mobiler Themenauswahl. Nur synthetische Daten.')
