"""Echte leere geschuetzte Installation: neun Haeuser, 72 Wohnungen, kein Rechteimport."""
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
from test_deployment_data import DeploymentDataTest,db
DeploymentDataTest.setUpClass();fixture=DeploymentDataTest();fixture.setUp();fixture.login();client=fixture.c
with db() as c:assert c.execute('SELECT count(*) FROM property_units').fetchone()[0]==0
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--no-sandbox']);pg=browser.new_page(viewport={'width':1440,'height':1000});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
    def handle(route):
        req=route.request;url=urlsplit(req.url);headers={k:v for k,v in req.headers.items() if k.lower() not in ['host','cookie','content-length']}
        r=client.open(url.path+('?' + url.query if url.query else ''),method=req.method,data=req.post_data_buffer,headers=headers,base_url='https://localhost')
        route.fulfill(status=r.status_code,headers={k:v for k,v in r.headers.items() if k.lower() not in ['set-cookie','content-length']},body=r.data);r.close()
    pg.route('https://localhost/**',handle);pg.goto('https://localhost/');pg.locator('.finance-kpis').wait_for()
    pg.get_by_role('button',name='Gebäude und Wohnungen',exact=True).click();pg.locator('#housing-building-select').wait_for()
    assert pg.locator('#housing-building-select option').count()==9
    houses=pg.evaluate("D.property.units.filter(u=>u.kind==='house').map(u=>({id:u.id,address:u.house}))")
    for house in houses:
        pg.locator('#housing-building-select').select_option(str(house['id']));assert pg.locator('.apartment-select-item').count()==8,house
    house=next(h for h in houses if h['address']=='Friedrichstraße 22');pg.locator('#housing-building-select').select_option(str(house['id']))
    pg.get_by_role('button',name='Wohnung 16',exact=False).click();assert 'Wohnung 16' in pg.locator('.apartment-detail-title').inner_text();assert '3. OG rechts' in pg.locator('.apartment-detail-title').inner_text()
    pg.set_viewport_size({'width':390,'height':844});assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth')
    Path('artifacts').mkdir(exist_ok=True);pg.screenshot(path='artifacts/haeuser-wohnungen-wiederhergestellt.png',full_page=True)
    with db() as c:
        before=[tuple(r) for r in c.execute('SELECT * FROM property_units ORDER BY id')]
        assert c.execute('SELECT count(*) FROM property_units WHERE owner_id IS NOT NULL').fetchone()[0]==0
        assert c.execute('SELECT count(*) FROM property_financials').fetchone()[0]==0
    pg.evaluate('refresh()');pg.locator('#housing-building-select').wait_for()
    with db() as c:assert before==[tuple(r) for r in c.execute('SELECT * FROM property_units ORDER BY id')]
    fixture.login('member');state=fixture.get('/api/state').json;assert len(state['property']['units'])==81;assert all(not u.get('structure_only') for u in state['property']['units']);assert not state['property']['financials'];assert state['housing_structure'] is None
    assert not errors,errors;browser.close()
print('Wohnungsspiegel-Browsercheck bestanden: leere Echtbetrieb-Struktur durch Admin sicher angelegt, 9 Gebaeude mit je 8 Wohnungen, Wohnung 16 korrekt, mobile Ansicht ohne Seitenueberlauf, wiederholtes Laden unveraendert, keine fremden Wohnungsrechte/Betraege erzeugt.')
