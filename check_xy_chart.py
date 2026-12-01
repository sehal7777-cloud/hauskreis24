"""Optionaler Browsertest gegen localhost:3000. Daten nur im Browser abgefangen, nie gespeichert."""
import json
from urllib.parse import urlparse,parse_qs
from playwright.sync_api import sync_playwright

def fixture(url):
    q=parse_qs(urlparse(url).query);view=q.get('view',['years'])[0];kind=q.get('kind',['actual'])[0]
    def row(id,label,value,partial=None):return {'id':id,'label':label,'year':id if view=='years' else None,'value_cents':value,'known_subtotal_cents':value if value is not None else partial,'complete':value is not None,'covered_units':1 if value is not None else 0,'expected_units':1,'source':'FIKTIVE BROWSERTESTDATEN','note':'Kein echter Wert'}
    rows=[row(y,str(y),v) for y,v in [(2021,100000),(2022,130000),(2023,None),(2024,140000),(2025,150000)]] if view=='years' else [row(1,'Test A',0),row(2,'Test B',500000),row(3,'Test C',None,120000)]
    return {'view':view,'scope':'weg','kind':kind,'metric':'annual_costs','metric_label':'FIKTIVER Diagrammtest','year':None,'period_years':[2021,2022,2023,2024,2025],'rows':rows,'complete_rows':sum(r['complete'] for r in rows),'total_rows':len(rows),'change':None,'warning':'Nur fiktive lokale Testdaten, nie gespeichert.'}

with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']);pg=b.new_page(viewport={'width':1500,'height':1050});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
    pg.route('**/api/comparison?**',lambda route:route.fulfill(status=200,content_type='application/json',body=json.dumps(fixture(route.request.url))))
    pg.goto('http://127.0.0.1:3000');pg.get_by_role('button',name='Testvorschau als Admin öffnen',exact=True).click();pg.get_by_role('button',name='WEG-Gesamtübersicht',exact=True).click();pg.wait_for_selector('.general-hero');pg.get_by_role('button',name='Kostenvergleich',exact=True).click();pg.wait_for_selector('.xy-svg')
    assert pg.locator('.xy-data-point').count()==4
    assert pg.locator('.xy-series-line').count()==2 # Fehlendes 2023 trennt zwei Liniensegmente.
    assert pg.locator('.xy-missing-group').count()==1
    assert pg.locator('.xy-x-axis-title').text_content()=='Jahr'
    assert pg.locator('.xy-y-axis-title').text_content()=='Kosten in €'
    pg.locator('.xy-point-group').first.focus();assert '1.000,00' in pg.locator('.xy-readout').inner_text()
    pg.get_by_role('button',name='Gebäude',exact=True).click();pg.locator('.xy-data-column').nth(1).wait_for()
    assert pg.locator('.xy-data-column').count()==2 # Explizite Null bleibt ein bekannter Wert.
    assert pg.locator('.xy-missing-group').count()==1 # Teilbetrag nicht als Säule.
    pg.set_viewport_size({'width':390,'height':844});assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth')
    assert pg.locator('.xy-chart-scroll').evaluate('el=>el.scrollWidth>el.clientWidth')
    assert not errors,errors
    print('XY-Browsertest: X-/Y-Achsen, unterbrochene Jahreslinien, Säulen, Null-/Fehlwerte, Tooltip und mobiles Scrollen korrekt.')
    b.close()
