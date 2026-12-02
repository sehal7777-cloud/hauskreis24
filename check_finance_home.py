"""Finanzstartseite und Uploadfluss ohne Live-Daten, Konten oder Versand."""
from pathlib import Path
from urllib.parse import urlsplit
import tempfile
from playwright.sync_api import sync_playwright, expect
from test_pdf_import import ImportTests,PLAN,make_pdf,app,db
ImportTests.setUpClass();fixture=ImportTests();fixture.setUp();client=fixture.c
Path('artifacts').mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as temp,sync_playwright() as p:
    pdf=Path(temp)/'synthetic-plan.pdf';make_pdf(pdf,PLAN)
    b=p.chromium.launch(args=['--no-sandbox']);pg=b.new_page(viewport={'width':1440,'height':1000});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
    def handle(route):
        req=route.request;url=urlsplit(req.url);headers={k:v for k,v in req.headers.items() if k.lower() not in ['host','cookie','content-length']}
        
        r=client.open(url.path+('?' + url.query if url.query else ''),method=req.method,data=req.post_data_buffer,headers=headers,base_url='https://localhost')
        route.fulfill(status=r.status_code,headers={k:v for k,v in r.headers.items() if k.lower() not in ['set-cookie','content-length']},body=r.data);r.close()
    pg.route('https://localhost/**',handle);pg.goto('https://localhost/');pg.locator('.finance-kpis').wait_for()
    assert '371.731,26' in pg.locator('.finance-kpis').inner_text()
    assert '14.133,66' in pg.locator('.finance-kpis').inner_text()
    assert pg.locator('.finance-svg').count()==2
    pg.locator('#finance-year').select_option('2024');assert '340.834,20' in pg.locator('.finance-kpis').inner_text()
    pg.locator('[data-finance-detail=repairs]').click();pg.get_by_role('heading',name='Was wurde unter Reparaturen gebucht?',exact=True).wait_for();assert pg.locator('.general-repair-table tbody tr').count()==46
    pg.locator('[data-page=overview]').first.click();pg.locator('[data-finance-kind=plan]').click();assert '396.293,20' in pg.locator('.finance-kpis').inner_text()
    pg.locator('#finance-year').select_option('2026');assert '357.063,84' in pg.locator('.finance-kpis').inner_text()
    pg.get_by_role('button',name='Beleg hochladen',exact=True).click();pg.locator('#upload-form input[name=file]').set_input_files({'name':'synthetic-plan.pdf','mimeType':'application/pdf','buffer':pdf.read_bytes()});pg.locator('#upload-form input[name=privacy_checked]').check();pg.locator('#upload-form button[type=submit]').click()
    # Keine weitere Auswertungsschaltflaeche noetig: Upload startet direkt die PDF-Pruefung.
    pg.locator('#pdf-cost-confirm').wait_for()
    pg.locator('#pdf-cost-confirm [name=community]').check();pg.locator('#pdf-cost-confirm [name=reviewed]').check();pg.locator('#pdf-cost-confirm button[type=submit]').click();pg.locator('#pdf-cost-confirm').wait_for(state='detached')
    pg.locator('.finance-kpis').wait_for();assert pg.evaluate('page')=='general';assert pg.evaluate('financeYear')==2027
    expect(pg.locator('.finance-kpis')).to_contain_text('700,00')
    with db() as c:
        assert c.execute('SELECT count(*) FROM property_financials').fetchone()[0]==0
        assert c.execute('SELECT count(*) FROM documents').fetchone()[0]==2
    pg.locator('[data-finance-kind=actual]').click();assert '371.731,26' in pg.locator('.finance-kpis').inner_text()
    # Auch die bereits vorher abgelegte Datei ist vorne als offener Import sichtbar.
    pg.locator('.finance-pending summary').click();pg.locator(f'[data-finance-review="{fixture.did}"]').click();pg.locator('#pdf-cost-confirm').wait_for()
    pg.locator('#pdf-cost-confirm [name=community]').check();pg.locator('#pdf-cost-confirm [name=reviewed]').check();pg.locator('#pdf-cost-confirm button[type=submit]').click();pg.locator('#pdf-cost-confirm').wait_for(state='detached');pg.locator('.finance-kpis').wait_for();expect(pg.locator('.finance-kpis')).to_contain_text('1.080,00')
    for width in [320,360,390,430,768]:
        pg.set_viewport_size({'width':width,'height':844});assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth'),width
    pg.set_viewport_size({'width':390,'height':844});pg.screenshot(path='artifacts/finanzstart-mobil-synthetisch.png',full_page=True)
    assert float(pg.locator('.finance-detail').first.locator('p').first.evaluate('e=>getComputedStyle(e).fontSize').replace('px',''))==13
    # Unangemeldete mobile Ansicht: kompakter Kopf und Eingaben ohne iOS-Fokuszoom.
    client=app.test_client();pg.goto('https://localhost/');pg.locator('#secure-login-form').wait_for()
    assert pg.locator('.auth-brand').evaluate('e=>e.getBoundingClientRect().height')<185
    assert pg.locator('#secure-login-form input[name=email]').evaluate('e=>getComputedStyle(e).fontSize')=='16px'
    assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth')
    pg.screenshot(path='artifacts/anmeldung-kompakt-synthetisch.png',full_page=True)
    assert not errors,errors;b.close()
print('Finanzstart-Browsercheck bestanden: vorhandene Kosten 2024/2025, Reparaturdetails, Plaene 2026/2027, echte Diagramme, PDF-Upload direkt zur Pruefung, Bestaetigung sichtbar auf der Startseite, keine Doppeladdition, kompakte mobile Anmeldung. Nur synthetische Uploads; keine Live-Aenderung.')
