from pathlib import Path
"""Live-Check der bereinigten Wirtschaftspläne 2026/2027, keine Datenänderungen."""
Path('artifacts').mkdir(exist_ok=True)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']);pg=b.new_page(viewport={'width':1500,'height':1050});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
    pg.goto('http://127.0.0.1:3000');pg.get_by_role('button',name='Testvorschau als Admin öffnen',exact=True).click();pg.get_by_role('button',name='WEG-Gesamtübersicht',exact=True).click();pg.locator('#general-plan-year').wait_for();pg.select_option('#general-plan-year','2026')
    assert '357.063,84' in pg.locator('.general-plan-hero').inner_text();assert pg.locator('.general-cost-table tbody tr').count()==18;assert 'Dachrinnenreinigung' in pg.locator('.general-cost-table').inner_text();assert '2026' in pg.get_by_role('link',name='Wirtschaftsplan als PDF').get_attribute('href')
    pg.get_by_role('button',name='Kostenvergleich',exact=True).click();pg.get_by_role('button',name='Planung',exact=True).click();pg.locator('.comparison-data-table tbody tr').filter(has_text='357.063,84').wait_for();assert pg.locator('.xy-data-point').count()==2;assert pg.locator('.xy-series-line').count()==1
    pg.screenshot(path='artifacts/hauskreis-24-planvergleich-2026-2027.png',full_page=True)
    with pg.expect_download() as download:pg.get_by_role('button',name='Diagramm als SVG',exact=False).click()
    download.value.save_as('artifacts/Hauskreis-24-Planvergleich-2026-2027.svg')
    pg.select_option('#comparison-metric','plan_cost_gutter_cleaning');pg.locator('.comparison-data-table tbody tr').filter(has_text='3.500,00').wait_for();assert pg.locator('.xy-data-point').count()==1
    pg.get_by_role('button',name='Abrechnung / Ist',exact=True).click();assert pg.locator('#comparison-metric').input_value()=='cost_gutter_cleaning';pg.locator('.xy-data-point').wait_for(state='detached')
    pg.set_viewport_size({'width':390,'height':844});assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth');assert not errors,errors
    b.close();print('Live: Planjahr2026, 18 Positionen, PDF-Link, echte Planlinie2026/27, SVG und fehlende Dachrinnen-Positionen korrekt; Mobilansicht ohne Seitenüberlauf.')
