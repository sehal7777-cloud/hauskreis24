"""PDF, Chat, Tastatur und mobile Dialoge: ausschliesslich synthetische Daten."""
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
from test_pdf_import import ImportTests,db,now
ImportTests.setUpClass();fixture=ImportTests();fixture.setUp();client=fixture.c
r=fixture.post('/api/topics',{'title':'Synthetisches Hausgespräch','body':'Eine rein synthetische Frage.'});assert r.status_code==200;tid=r.json['id']
fixture.login('member');assert fixture.post(f'/api/topics/{tid}/comments',{'body':'Antwort einer anderen Person.'}).status_code==200;fixture.login('admin')
Path('artifacts').mkdir(exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--no-sandbox']);pg=browser.new_page(viewport={'width':1440,'height':1000},has_touch=True);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
    def handle(route):
        req=route.request;url=urlsplit(req.url);headers={k:v for k,v in req.headers.items() if k.lower() not in ['host','cookie','content-length']}
        r=client.open(url.path+('?' + url.query if url.query else ''),method=req.method,data=req.post_data_buffer,headers=headers,base_url='https://localhost')
        route.fulfill(status=r.status_code,headers={k:v for k,v in r.headers.items() if k.lower() not in ['set-cookie','content-length']},body=r.data);r.close()
    pg.add_init_script("window.cspViolations=[];document.addEventListener('securitypolicyviolation',e=>window.cspViolations.push(e.violatedDirective))");pg.route('https://localhost/**',handle);pg.goto('https://localhost/');pg.locator('.app-shell').wait_for()
    assert pg.locator('.top-actions [data-page=discussions]').count()==1
    assert pg.locator('.sidebar [data-page=discussions]').count()==0
    pg.set_viewport_size({'width':390,'height':844})
    # Auswertungsdialog, Original-PDF, Rueckkehr und sichtbare feste Schliesssteuerung.
    pg.evaluate(f'(async()=>{{const p=await api("documents/{fixture.did}/cost-preview",{{}});pdfCostReview(p,{fixture.did})}})()');pg.locator('#pdf-cost-confirm').wait_for();assert pg.locator('.pdf-review-modal').count()==1
    assert pg.locator('td[data-label="WEG gesamt"]').count()>0
    pg.screenshot(path='artifacts/pdf-pruefung-mobil-synthetisch.png')
    pg.get_by_role('link',name='Original zum Prüfen öffnen').click();pg.locator('.pdf-preview-frame canvas').wait_for();assert pg.locator('.modal').count()==1
    close=pg.get_by_role('button',name='Schließen',exact=True);assert close.is_visible();assert close.bounding_box()['y']>=0
    pg.get_by_role('button',name='Zurück zur Zahlenprüfung').click();pg.locator('#pdf-cost-confirm').wait_for();pg.locator('.modal-drag-handle').dispatch_event('touchstart',{'touches':[{'identifier':1,'clientX':150,'clientY':50}]});pg.locator('.modal-drag-handle').dispatch_event('touchend',{'changedTouches':[{'identifier':1,'clientX':150,'clientY':160}]});assert pg.locator('.modal').count()==0;assert not pg.evaluate('document.querySelector("#app").inert')
    # Dokument-PDF im Canvas hat dieselbe feste Schliessleiste.
    pg.evaluate(f'apartmentViewFile({fixture.did})');pg.locator('.document-canvas-pages canvas').first.wait_for();pg.locator('.modal-body').evaluate('e=>e.scrollTop=e.scrollHeight');assert pg.get_by_role('button',name='Schließen',exact=True).is_visible();pg.keyboard.press('Escape')
    pg.evaluate('uxOpenPdf("/api/general/report?year=2025","Synthetischer PDF-Bericht",null)');pg.locator('.pdf-preview-frame canvas').first.wait_for();pg.get_by_role('button',name='Fenster schließen',exact=True).click()
    pg.set_viewport_size({'width':1440,'height':1000});pg.evaluate('page="general";render()');pg.locator('.finance-kpis strong').first.wait_for()
    for width in [1440,1024,390,360]:
        pg.set_viewport_size({'width':width,'height':950});boxes=pg.locator('.finance-kpis strong').evaluate_all('els=>els.map(e=>({y:e.getBoundingClientRect().y,x:e.getBoundingClientRect().x}))');assert abs(boxes[0]['y']-boxes[1]['y'])<1,(width,boxes)
        assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth'),width
    assert not pg.evaluate('window.cspViolations'),pg.evaluate('window.cspViolations');assert not errors,errors;browser.close()
print('Dialogcheck bestanden: geordnete PDF-Pruefung, Original/Rueckkehr, mobiles Wischen, Canvas-PDF und Bericht schliessen, feste KPIs ohne Ueberlauf, unveraenderte CSP. Nur synthetische Daten.')
