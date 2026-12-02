"""Synthetischer Oberflaechencheck: Menue, Eigentuemerliste, Grafikgesten und Schrift."""
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
from test_pdf_import import ImportTests

ImportTests.setUpClass();fixture=ImportTests();fixture.setUp();assert fixture.confirm(fixture.preview()).status_code==200
client=fixture.c;Path('artifacts').mkdir(exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--no-sandbox']);pg=browser.new_page(viewport={'width':1440,'height':1000},has_touch=True);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
    def handle(route):
        req=route.request;url=urlsplit(req.url);headers={k:v for k,v in req.headers.items() if k.lower() not in ['host','cookie','content-length']}
        r=client.open(url.path+('?' + url.query if url.query else ''),method=req.method,data=req.post_data_buffer,headers=headers,base_url='https://localhost')
        route.fulfill(status=r.status_code,headers={k:v for k,v in r.headers.items() if k.lower() not in ['set-cookie','content-length']},body=r.data);r.close()
    pg.route('https://localhost/**',handle);pg.goto('https://localhost/');pg.locator('.app-shell').wait_for()
    pg.locator('[data-page=members]').first.click();pg.get_by_role('heading',name='Eigentümerverzeichnis',exact=True).wait_for();assert pg.locator('.contacts-table tbody tr').count()==1
    pg.locator('[data-contacts-tab=accounts]').click();pg.locator('[data-ui-owner-list]').click();assert pg.locator('.contacts-table').count()==1
    pg.locator('#contacts-search').fill('not-a-real-owner');pg.locator('[data-ui-owner-list]').click();assert pg.locator('#contacts-search').input_value()==''
    pg.evaluate('D.owners=[];render()');pg.get_by_role('heading',name='Noch keine Eigentümerliste in dieser Installation').wait_for();pg.get_by_role('button',name='Private Eigentümerliste importieren',exact=True).click();pg.locator('#contacts-import-form').wait_for();pg.get_by_role('button',name='Schließen',exact=True).first.click();pg.evaluate('refresh()')
    pg.locator('[data-page=documents]').first.click();upload=pg.get_by_role('button',name='Datei hochladen',exact=True);assert float(upload.evaluate('e=>getComputedStyle(e).fontSize').replace('px',''))>=15
    assert upload.locator('svg').evaluate('e=>e.getBoundingClientRect().width')>=23
    pg.locator('[data-page=comparison]').first.click();pg.locator('.xy-tools').wait_for();pg.locator('[data-xy-zoom=in]').click();assert float(pg.locator('.xy-chart').get_attribute('data-zoom'))>1
    pg.locator('[data-xy-zoom=reset]').click();assert pg.locator('.xy-chart').get_attribute('data-zoom')=='1'
    # Zwei echte Pointer-Event-Stroeme testen die Pinch-Zoom-Berechnung.
    stage=pg.locator('.xy-interactive')
    for typ,pid,x in [('pointerdown',1,120),('pointerdown',2,220),('pointermove',2,320)]:stage.dispatch_event(typ,{'pointerId':pid,'pointerType':'touch','button':0,'clientX':x,'clientY':200})
    assert float(pg.locator('.xy-chart').get_attribute('data-zoom'))==2
    for pid in [1,2]:stage.dispatch_event('pointerup',{'pointerId':pid,'pointerType':'touch','button':0})
    before=pg.locator('.xy-svg').get_attribute('viewBox');box=stage.bounding_box();pg.mouse.move(box['x']+box['width']/2,box['y']+box['height']/2);pg.mouse.down();pg.mouse.move(box['x']+box['width']/2+50,box['y']+box['height']/2+20,steps=4);pg.mouse.up();assert pg.locator('.xy-svg').get_attribute('viewBox')!=before
    grip=pg.locator('.xy-resize-handle');grip.scroll_into_view_if_needed();box=grip.bounding_box();old_height=stage.evaluate('e=>e.clientHeight');pg.mouse.move(box['x']+20,box['y']+20);pg.mouse.down();pg.mouse.move(box['x']-60,box['y']+90,steps=5);pg.mouse.up();assert stage.evaluate('e=>e.clientHeight')>old_height
    pg.screenshot(path='artifacts/ui-diagramm-synthetisch.png',full_page=True)
    pg.set_viewport_size({'width':390,'height':844});pg.locator('[data-act=menu]').click();pg.wait_for_function("() => document.querySelector('.sidebar').classList.contains('open')");pg.locator('.sidebar-close').click();assert pg.locator('[data-act=menu]').get_attribute('aria-expanded')=='false'
    pg.locator('[data-act=menu]').click();pg.mouse.click(370,400);assert pg.locator('[data-act=menu]').get_attribute('aria-expanded')=='false'
    pg.locator('[data-act=menu]').click();pg.locator('.sidebar').dispatch_event('touchstart',{'touches':[{'identifier':1,'clientX':250,'clientY':200}]});pg.locator('.sidebar').dispatch_event('touchend',{'changedTouches':[{'identifier':1,'clientX':90,'clientY':205}]});assert pg.locator('[data-act=menu]').get_attribute('aria-expanded')=='false'
    pg.locator('[data-act=menu]').click();pg.locator('.sidebar .brand').click();assert pg.locator('[data-act=menu]').get_attribute('aria-expanded')=='false';assert pg.evaluate('page')=='overview'
    pg.locator('[data-act=menu]').click();pg.keyboard.press('Escape');assert pg.locator('[data-act=menu]').get_attribute('aria-expanded')=='false'
    pg.locator('[data-act=menu]').click();pg.locator('[data-page=members]').first.click();pg.locator('.contacts-table').wait_for();assert pg.locator('[data-act=menu]').get_attribute('aria-expanded')=='false'
    assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth');pg.screenshot(path='artifacts/ui-eigentuemer-mobil-synthetisch.png',full_page=True)
    for width in [360,768,900,1024,1440]:
        pg.set_viewport_size({'width':width,'height':950});assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth'),width
    assert not errors,errors;browser.close()
print('UI-Browsercheck bestanden: lesbare Uploadtaste, Eigentuemerliste statt Kontenfilter, ausdruecklicher Leerzustand, Menue schliessen per Aussenklick/Schaltflaeche/Wischen/Startseite/Escape/Navigation, Grafikzoom/Pinch/Pan/Groessengriff, responsive Ansichten. Nur synthetische Daten.')
