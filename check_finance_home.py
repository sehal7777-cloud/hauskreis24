"""Finanzstartseite und Uploadfluss ohne Live-Daten, Konten oder Versand."""
from pathlib import Path
from urllib.parse import urlsplit
import tempfile
from playwright.sync_api import sync_playwright, expect
from test_pdf_import import ImportTests,PLAN,ACTUAL,make_pdf,app,db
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
    pg.locator('#finance-year').select_option('2022');expect(pg.locator('.finance-kpis')).to_contain_text('284.970,92')
    pg.locator('#finance-year').select_option('2023');expect(pg.locator('.finance-kpis')).to_contain_text('281.607,11');expect(pg.locator('.finance-context').last).to_contain_text('-54,45')
    pg.locator('[data-finance-detail=costs]').click();pg.locator('.general-cost-table').wait_for();expect(pg.locator('.general-cost-table')).to_contain_text('Ertrag · kostenmindernd')
    pg.locator('[data-general-tab=repairs]').click();expect(pg.locator('.content')).to_contain_text('Keine Reparatur-Einzelbuchungen');assert pg.locator('.general-repair-table').count()==0
    pg.locator('[data-page=overview]').first.click();pg.locator('[data-finance-compare]').first.click();pg.locator('.comparison-data-table').wait_for()
    for year in [2022,2023,2024,2025]:expect(pg.locator('.comparison-data-table')).to_contain_text(str(year))
    pg.screenshot(path='artifacts/archiv-2022-2027-desktop.png',full_page=True)
    pg.set_viewport_size({'width':390,'height':844});assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth');pg.screenshot(path='artifacts/archiv-2022-2027-mobil.png',full_page=True)
    pg.set_viewport_size({'width':1440,'height':1000});pg.locator('[data-page=overview]').first.click()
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
    # Three further actual invoices: real synthetic upload/parser/confirm round trips.
    for year in [2022,2023,2026]:
        extra=Path(temp)/f'synthetic-actual-{year}.pdf';make_pdf(extra,ACTUAL.replace('2025',str(year)))
        pg.get_by_role('button',name='Beleg hochladen',exact=True).click()
        pg.locator('#upload-form input[name=file]').set_input_files({'name':extra.name,'mimeType':'application/pdf','buffer':extra.read_bytes()})
        pg.locator('#upload-form input[name=privacy_checked]').check()
        if year==2022:pg.evaluate("()=>{const original=api;let failed=false;api=async(...args)=>{if(args[0]==='state'&&!failed){failed=true;throw Error('SYNTHETIC reload failed')}return original(...args)}}")
        pg.locator('#upload-form button[type=submit]').click()
        pg.locator('#pdf-cost-confirm').wait_for()
        if year==2022:expect(pg.locator('#toasts')).to_contain_text('Datei gespeichert. Nur das Nachladen')
        pg.locator('#pdf-cost-confirm [name=community]').check();pg.locator('#pdf-cost-confirm [name=reviewed]').check();pg.locator('#pdf-cost-confirm button[type=submit]').click()
        pg.locator('.finance-kpis').wait_for();expect(pg.locator('#finance-year')).to_have_value(str(year));expect(pg.locator('.finance-kpis')).to_contain_text('1.080,00')
    pg.locator('[data-finance-compare]').first.click();pg.locator('.comparison-data-table').wait_for()
    for year in [2022,2023,2026]:expect(pg.locator('.comparison-data-table')).to_contain_text(str(year))
    pg.locator('[data-page=overview]').first.click();pg.locator('.finance-kpis').wait_for()
    # No real network wait: virtual-clock test of API deadlines, including response-body wait.
    pg.clock.install()
    pg.evaluate("""()=>{window.realUploadTestFetch=window.fetch;window.fetch=(url,opt)=>new Promise((resolve,reject)=>opt.signal.addEventListener('abort',()=>reject(new DOMException('Aborted','AbortError'))));window.timeoutTestResult=null;api('state').catch(e=>window.timeoutTestResult=e.message)}""")
    pg.clock.run_for(45001);assert 'Laden dauert zu lange' in pg.evaluate('timeoutTestResult')
    pg.evaluate("""()=>{window.timeoutTestResult=null;api('documents',new FormData()).catch(e=>window.timeoutTestResult=e.message)}""")
    pg.clock.run_for(90001);assert 'bereits gespeichert' in pg.evaluate('timeoutTestResult')
    pg.evaluate("""()=>{window.fetch=(url,opt)=>Promise.resolve({headers:new Headers(),ok:true,status:200,json:()=>new Promise((resolve,reject)=>opt.signal.addEventListener('abort',()=>reject(new DOMException('Aborted','AbortError'))))});window.timeoutTestResult=null;api('state').catch(e=>window.timeoutTestResult=e.message)}""")
    pg.clock.run_for(45001);assert 'Laden dauert zu lange' in pg.evaluate('timeoutTestResult')
    pg.evaluate('window.fetch=window.realUploadTestFetch');pg.clock.resume()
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
print('Finanzstart-Browsercheck bestanden: vorhandene Kosten 2024/2025, Reparaturdetails, Plaene 2026/2027, echte Diagramme, mehrere aufeinanderfolgende PDF-Uploads mit Jahresvergleich, begrenzte API-Wartezeit auch beim Antwortinhalt, Bestaetigung sichtbar auf der Startseite, keine Doppeladdition, kompakte mobile Anmeldung. Nur synthetische Uploads; keine Live-Aenderung.')
