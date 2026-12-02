"""Synthetischer Browsercheck der PDF-Pruefung; keine echten Dateien/kein Versand.
Der separate check_upload_access prueft den produktiven Admin-OTP-Layer.
"""
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
from test_pdf_import import ImportTests,PLAN

ImportTests.setUpClass();fixture=ImportTests();fixture.setUp();client=fixture.c
Path('artifacts').mkdir(exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--no-sandbox']);page=browser.new_page(viewport={'width':1440,'height':1000});errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    def handle(route):
        req=route.request;url=urlsplit(req.url)
        headers={k:v for k,v in req.headers.items() if k.lower() not in ['host','cookie','content-length']}
        response=client.open(url.path+('?' + url.query if url.query else ''),method=req.method,data=req.post_data_buffer,headers=headers,base_url='https://localhost')
        route.fulfill(status=response.status_code,headers={k:v for k,v in response.headers.items() if k.lower() not in ['set-cookie','content-length']},body=response.data);response.close()
    page.route('https://localhost/**',handle);page.goto('https://localhost/');page.locator('.app-shell').wait_for()
    page.get_by_role('button',name='Dokumente',exact=True).click();page.locator('.pdf-cost-entry summary').click();page.get_by_role('button',name='PDF-Zahlen prüfen',exact=True).click()
    page.locator('#pdf-cost-preview button').click();form=page.locator('#pdf-cost-confirm');form.wait_for()
    assert not form.locator('[name=community]').is_checked();assert not form.locator('[name=personal]').is_checked()
    assert page.get_by_role('columnheader',name='Ihr Anteil (privat)').count()==1
    page.set_viewport_size({'width':390,'height':844});assert not page.evaluate('document.documentElement.scrollWidth>innerWidth')
    page.set_viewport_size({'width':1440,'height':1000});page.screenshot(path='artifacts/pdf-pruefung-synthetisch.png',full_page=True)
    for name in ['community','personal','reviewed']:form.locator('[name='+name+']').check()
    form.locator('button[type=submit]').click();page.locator('#pdf-cost-confirm').wait_for(state='detached')
    page.get_by_text('bestätigte Werte übernommen.',exact=False).wait_for();page.locator('.finance-kpis').wait_for();page.locator('[data-finance-compare]').first.click();page.locator('.comparison-chart-card').wait_for()
    assert page.evaluate('comparisonKind')=='actual';assert page.evaluate('comparisonYear')=='all'
    assert page.evaluate('comparisonResult.rows.find(r=>r.year===2025).value_cents')==108000
    # Ein zweiter Beleg bleibt Planung und ersetzt keine Ist-Finanzdaten.
    did=fixture.document(PLAN);page.evaluate('refresh()');page.locator('[data-page=documents]').first.click();page.locator('.pdf-cost-entry summary').click();page.get_by_role('button',name='PDF-Zahlen prüfen',exact=True).click()
    page.locator('#pdf-cost-preview select').select_option(str(did));page.locator('#pdf-cost-preview button').click();form.wait_for()
    for name in ['community','personal','reviewed']:form.locator('[name='+name+']').check()
    form.locator('button[type=submit]').click();page.locator('#pdf-cost-confirm').wait_for(state='detached')
    page.locator('.finance-kpis').wait_for();page.locator('[data-finance-compare]').first.click();page.wait_for_function("() => comparisonResult?.kind==='plan' && comparisonResult?.rows?.some(r=>r.year===2027&&r.value_cents===70000)")
    assert page.evaluate('comparisonYear')=='all'
    assert not errors,errors;browser.close()
print('PDF-Browsercheck bestanden: vorhandene Datei, getrennte Spalten/Zielbereiche, mobile Pruefansicht, Bestaetigung und sichtbarer Ist-/Planvergleich. Nur synthetische Daten.')
