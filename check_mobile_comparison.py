"""Mobile Vergleichsseite: echte Inhalte, lokale Testdaten, keine Originale/Mails."""
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
from test_pdf_import import ImportTests
ImportTests.setUpClass();fixture=ImportTests();fixture.setUp();assert fixture.confirm(fixture.preview()).status_code==200
client=fixture.c;Path('artifacts').mkdir(exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--no-sandbox'])
    for width in [320,360,375,390,430,600]:
        pg=browser.new_page(viewport={'width':width,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
        def handle(route):
            req=route.request;url=urlsplit(req.url);headers={k:v for k,v in req.headers.items() if k.lower() not in ['host','cookie','content-length']}
            r=client.open(url.path+('?' + url.query if url.query else ''),method=req.method,data=req.post_data_buffer,headers=headers,base_url='https://localhost')
            route.fulfill(status=r.status_code,headers={k:v for k,v in r.headers.items() if k.lower() not in ['set-cookie','content-length']},body=r.data);r.close()
        pg.route('https://localhost/**',handle);pg.goto('https://localhost/');pg.locator('.app-shell').wait_for()
        pg.evaluate("page='comparison';comparisonYear='2025';comparisonMetric='cost_caretaker';render()")
        pg.wait_for_function("() => comparisonResult?.metric==='cost_caretaker' && !!document.querySelector('.xy-svg')")
        def assert_fit():
            assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth'),('page overflow',width)
            for selector in ['.xy-export-actions .btn','.xy-tools .btn','.xy-size-tools','.xy-interactive','.comparison-chart-card']:
                for item in pg.locator(selector).all():
                    b=item.bounding_box();assert b['x']>=-1 and b['x']+b['width']<=width+1,(selector,width,b)
        assert_fit()
        assert pg.locator('.xy-svg').evaluate('e=>e.getScreenCTM().a')>=.85,('chart labels too small',width)
        assert pg.locator('.xy-interactive').evaluate('e=>e.clientHeight')<=340
        assert pg.locator('.xy-svg').evaluate('e=>e.getBoundingClientRect().top-e.parentElement.getBoundingClientRect().top')<5
        pg.locator('[data-xy-zoom=in]').click();assert float(pg.locator('.xy-chart').get_attribute('data-zoom'))>1
        pg.locator('[data-xy-zoom=reset]').click()
        if width==390:
            pg.locator('.comparison-chart-card').screenshot(path='artifacts/mobil-vergleich-390-synthetisch.png')
        # Fehlende Kennzahl: kompakter, im Plot begrenzter Hinweis statt Nullwerten.
        pg.evaluate("comparisonMetric='cost_doors';comparisonYear='2035';comparisonResult=null;render()")
        pg.wait_for_function("() => comparisonResult?.metric==='cost_doors' && !!document.querySelector('.xy-svg')")
        assert_fit();assert pg.locator('.xy-svg').get_by_text('Keine vollständigen Werte',exact=True).count()==1
        # Vergroesserte Beschriftung darf die Exporttasten nicht aus dem Bild druecken.
        pg.evaluate("document.querySelectorAll('.xy-export-actions .btn').forEach(e=>e.style.fontSize='22px')");assert_fit()
        assert not errors,errors;pg.close()
    browser.close()
print('Mobilvergleich bestanden: frische Ansichten 320/360/375/390/430/600px, Exporttasten und Steuerung innerhalb des Viewports, lesbare SVG-Skalierung ohne obere Leerflaeche, fehlende Werte, Zoom und vergroesserte Tastenbeschriftung. Chromium-Touchemulation; kein physisches iPhone.')
