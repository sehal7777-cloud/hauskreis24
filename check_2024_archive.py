from pathlib import Path
"""Live-Prüfung des bereinigten 2024-Archivs, keine Datenänderungen."""
Path('artifacts').mkdir(exist_ok=True)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']);pg=b.new_page(viewport={'width':1500,'height':1050});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
    pg.goto('http://127.0.0.1:3000');pg.get_by_role('button',name='Testvorschau als Admin öffnen',exact=True).click();pg.get_by_role('button',name='WEG-Gesamtübersicht',exact=True).click();pg.wait_for_selector('.general-hero');pg.select_option('#general-year','2024');assert '340.834,20' in pg.locator('.general-hero').inner_text()
    pg.get_by_role('button',name='Kosten 2024',exact=True).click();assert pg.locator('.general-cost-table tbody tr').count()==26
    assert '57.155,08' in pg.locator('main').inner_text();pg.get_by_role('button',name='Reparaturen 2024',exact=True).click();assert pg.locator('.general-repair-table tbody tr').count()==46
    pg.locator('[data-general-record]').first.click();assert '2024' in pg.locator('#modal-root').inner_text();pg.keyboard.press('Escape')
    pg.get_by_role('button',name='Kostenvergleich',exact=True).click();pg.wait_for_selector('.xy-svg');assert pg.locator('.xy-data-point').count()==2;assert pg.locator('.xy-series-line').count()==1
    pg.screenshot(path='artifacts/Hauskreis-Kostenvergleich-2024-2025.png',full_page=True)
    with pg.expect_download() as download:pg.get_by_role('button',name='Diagramm als SVG',exact=False).click()
    download.value.save_as('artifacts/Hauskreis-XY-Kostenvergleich.svg')
    pg.set_viewport_size({'width':390,'height':844});assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth');pg.screenshot(path='artifacts/Hauskreis-Kostenvergleich-2024-2025-mobil.png',full_page=True)
    assert not errors,errors;b.close();print('Live: 2024 Auswahl, 26 Kosten, 46 Reparaturen, Modal, echte 2024/2025 Linie, SVG-Export und Mobilansicht fehlerfrei.')
