"""Tests ausschließlich mit dem ausdrücklich freigegebenen, bereinigten Gesamtdatensatz."""
import os,tempfile,shutil,json,unittest,csv,io
from pathlib import Path
TMP=tempfile.TemporaryDirectory();os.environ['DATA_DIR']=TMP.name;os.environ['APP_PREVIEW']='1'
shutil.copyfile(Path(__file__).parent/'freigegebene_daten/weg_gesamt.json',Path(TMP.name)/'weg_general.json')
from app import app

class GeneralTest(unittest.TestCase):
    def setUp(self):
        self.c=app.test_client(use_cookies=False);r=self.c.get('/api/session');self.token=r.headers['X-Hauskreis-Preview-Session'];csrf=r.json['csrf']
        r=self.c.post('/api/demo',json={'role':'admin'},headers={'X-Hauskreis-Preview-Session':self.token,'X-CSRF-Token':csrf});self.token=r.headers['X-Hauskreis-Preview-Session']
    def get(self,path):return self.c.get(path,headers={'X-Hauskreis-Preview-Session':self.token})
    def test_01_general_totals(self):
        g=self.get('/api/state').json['general'];a=g['annual'];p=g['plan'];r=g['repairs']
        self.assertEqual(sum(x['cents'] for x in a['entries']),a['costs_cents'])
        self.assertEqual(a['costs_cents']+a['reserve_net_cents'],a['statement_total_cents'])
        self.assertEqual(a['reserve_contribution_cents']-a['reserve_withdrawal_cents'],a['reserve_net_cents'])
        self.assertEqual(sum(x['cents'] for x in a['reserve_paid_entries']),a['reserve_paid_closing_cents'])
        self.assertEqual(len(r['entries']),48);self.assertEqual(sum(x['cents'] for x in r['entries']),r['total_cents'])
        self.assertEqual(sum(x['cents'] for x in p['entries'])+p['reserve_contribution_cents'],p['total_cents'])
    def test_02_no_private_fields(self):
        g=self.get('/api/state').json['general'];text=json.dumps(g,ensure_ascii=False)
        for value in ['Friedrichstraße','Dresdener','IBAN','Einzelanteil vertraulich']:
            self.assertNotIn(value,text)
        for row in g['repairs']['entries']:
            self.assertEqual(set(row),{'id','reference','date','title','category','cents','source_page'})
            self.assertNotIn('Whg',row['title']);self.assertNotIn('Haus 22',row['title'])
        for k in ['own_share','monthly','user','owner','unit_id','iban','file','address']:self.assertNotIn(k,g['plan'])
    def test_03_report_and_csv(self):
        r=self.get('/api/general/report');self.assertEqual(r.status_code,200);self.assertTrue(r.data.startswith(b'%PDF'))
        r=self.get('/api/general/repairs.csv');data=list(csv.reader(io.StringIO(r.data.decode('utf-8-sig')),delimiter=';'));self.assertEqual(len(data),49)
        self.assertEqual(len(data[0]),6)
    def test_05_archive_2024_totals_and_privacy(self):
        g=self.get('/api/state').json['general'];d=g['annual_archive'][0];a=d['annual'];r=d['repairs'];rr=d['reserve_repairs']
        self.assertEqual(a['year'],2024);self.assertEqual(len(a['entries']),26)
        self.assertEqual(sum(e['cents'] for e in a['entries']),45559258)
        self.assertEqual(a['costs_cents']+a['reserve_net_cents'],34083420)
        self.assertEqual(a['reserve_contribution_cents']-a['reserve_withdrawal_cents'],a['reserve_net_cents'])
        self.assertEqual(sum(e['cents'] for e in a['reserve_paid_entries']),1934190)
        self.assertEqual((len(r['entries']),sum(e['cents'] for e in r['entries'])),(46,2834410))
        self.assertEqual((len(rr['entries']),sum(e['cents'] for e in rr['entries'])),(13,5715508))
        text=json.dumps(d,ensure_ascii=False)
        for forbidden in ['IBAN','Persönlicher Monatsvorschuss','Privater Testname']:
            self.assertNotIn(forbidden,text)
        self.assertTrue(any(y['year']==2024 and y['has_actual'] for y in self.get('/api/state').json['comparison']['years']))
        rows=self.get('/api/comparison?view=years').json['rows']
        self.assertEqual(next(x for x in rows if x['year']==2024)['value_cents'],34083420)
        for metric,value in [('operating_costs',45559258),('heating',16461641),('repairs',2834410)]:
            rows=self.get('/api/comparison?view=years&metric='+metric).json['rows']
            self.assertEqual(next(x for x in rows if x['year']==2024)['value_cents'],value)
        # Keine automatische Verteilung auf Gebäude oder Wohnungen.
        rows=self.get('/api/comparison?view=buildings&year=2024').json['rows']
        self.assertTrue(all(x['value_cents'] is None for x in rows))
    def test_06_archive_exports(self):
        r=self.get('/api/general/repairs.csv?year=2024')
        self.assertIn('2024',r.headers['Content-Disposition'])
        self.assertEqual(len(list(csv.reader(io.StringIO(r.data.decode('utf-8-sig')),delimiter=';'))),47)
        r=self.get('/api/general/report?year=2024');self.assertEqual(r.status_code,200);self.assertTrue(r.data.startswith(b'%PDF'))
        self.assertIn('2024',r.headers['Content-Disposition'])
        self.assertEqual(self.get('/api/general/report?year=2021').status_code,404)
        self.assertEqual(self.get('/api/general/report?year=nope').status_code,400)

    def test_07_all_source_costs_comparable(self):
        from cost_catalog import metric_key,category_key
        g=self.get('/api/state').json['general'];catalog=self.get('/api/state').json['comparison']['metrics']
        for kind,record in [('actual',g['annual']),('actual',g['annual_archive'][0]['annual']),('plan',g['plan'])]:
            for e in record['entries']:
                key=metric_key(category_key(e['label']),kind);self.assertIn(key,catalog)
                result=self.get(f'/api/comparison?view=years&kind={kind}&metric={key}&year={record["year"]}').json
                self.assertEqual(result['rows'][0]['value_cents'],e['cents'],(record['year'],e['label']))
    def test_08_missing_cost_not_zero_and_no_fee_conflation(self):
        r=self.get('/api/comparison?view=years&metric=cost_winter&year=2024').json['rows'][0]
        self.assertIsNone(r['value_cents']);self.assertFalse(r['complete'])
        for metric,value in [('cost_caretaker',2697064),('cost_legal_advice',137969),('cost_management',1716180),('cost_building_insurance',1734003)]:
            r=self.get('/api/comparison?view=years&metric='+metric+'&year=2024').json['rows'][0];self.assertEqual(r['value_cents'],value)
        for metric,value in [('cost_utility_collection',53044),('cost_reminders',9044)]:
            r=self.get('/api/comparison?view=years&metric='+metric+'&year=2025').json['rows'][0];self.assertEqual(r['value_cents'],value)
        self.assertEqual(self.get('/api/comparison?kind=actual&metric=plan_cost_caretaker').status_code,400)
    def test_09_category_sums_and_reserves(self):
        for metric,value in [('non_recoverable',22484977),('recoverable',23074281),('reserve_contribution',5000016),('reserve_withdrawal',16475854),('reserve_closing',1934190)]:
            self.assertEqual(self.get('/api/comparison?metric='+metric+'&year=2024').json['rows'][0]['value_cents'],value)
        for metric,value in [('plan_recoverable',29835640),('plan_non_recoverable',4793680)]:
            self.assertEqual(self.get('/api/comparison?kind=plan&metric='+metric+'&year=2027').json['rows'][0]['value_cents'],value)
    def test_10_explicit_aliases_and_future_unknown_category(self):
        from cost_catalog import category_key,add_cost_metrics,metric_key
        self.assertEqual(category_key('Hausmeister-/Gartenpflege'),category_key('Hausmeister- und Gartenpflege'))
        self.assertNotEqual(category_key('Mahngebühren / Inkasso Versorger'),category_key('Mahngebühren – Gesamtsumme'))
        label='Fiktive neue Prüfkosten';metrics={};add_cost_metrics(metrics,{'annual':{'entries':[{'label':label,'cents':0}]},'plan':{'entries':[]}})
        self.assertIn(metric_key(category_key(label),'actual'),metrics);self.assertIn(metric_key(category_key(label),'plan'),metrics)

    def test_11_plan_archive_2026_totals_and_every_position(self):
        from cost_catalog import metric_key,category_key
        g=self.get('/api/state').json['general'];p=g['plan_archive'][0]['plan']
        self.assertEqual(p['year'],2026);self.assertEqual(len(p['entries']),18)
        self.assertEqual(sum(x['cents'] for x in p['entries']),30706384)
        self.assertEqual(p['expenses_cents']+p['reserve_contribution_cents'],35706384)
        self.assertEqual(sum(x['cents'] for x in p['entries'] if x['group']=='recoverable'),25515640)
        self.assertEqual(sum(x['cents'] for x in p['entries'] if x['group']=='non_recoverable'),5190744)
        for e in p['entries']:
            key=metric_key(category_key(e['label']),'plan');r=self.get('/api/comparison?kind=plan&metric='+key+'&year=2026').json
            self.assertEqual(r['rows'][0]['value_cents'],e['cents'],e['label'])
        y=next(y for y in self.get('/api/state').json['comparison']['years'] if y['year']==2026)
        self.assertTrue(y['has_plan']);self.assertFalse(y['has_actual'])
    def test_12_plan_comparison_not_actual_and_missing_not_zero(self):
        r=self.get('/api/comparison?kind=plan&metric=plan_total').json;byyear={x['year']:x for x in r['rows']}
        self.assertEqual(byyear[2026]['value_cents'],35706384);self.assertEqual(byyear[2027]['value_cents'],39629320)
        self.assertEqual(r['change']['delta_cents'],3922936)
        self.assertIsNone(self.get('/api/comparison?metric=annual_costs&year=2026').json['rows'][0]['value_cents'])
        self.assertIsNone(self.get('/api/comparison?kind=plan&metric=plan_cost_gutter_cleaning&year=2027').json['rows'][0]['value_cents'])
        self.assertIsNone(self.get('/api/comparison?kind=plan&metric=plan_cost_winter&year=2026').json['rows'][0]['value_cents'])
        for metric,value in [('plan_cost_caretaker',3000000),('plan_cost_heat_water',18000000),('plan_cost_gutter_cleaning',350000),('plan_expenses',30706384),('plan_reserve',5000000)]:
            self.assertEqual(self.get('/api/comparison?kind=plan&metric='+metric+'&year=2026').json['rows'][0]['value_cents'],value)
    def test_13_plan_exports_year_correct_and_private_free(self):
        from pypdf import PdfReader
        r=self.get('/api/general/plan/report?year=2026');self.assertEqual(r.status_code,200);self.assertIn('2026',r.headers['Content-Disposition'])
        text=' '.join(p.extract_text() for p in PdfReader(io.BytesIO(r.data)).pages)
        self.assertIn('357.063,84',text);self.assertIn('Dachrinnenreinigung',text)
        for forbidden in ['IBAN','Persönlicher Monatsvorschuss','Privater Testname']:self.assertNotIn(forbidden,text)
        r=self.get('/api/general/report?year=2024&plan_year=2026');self.assertEqual(r.status_code,200);self.assertIn('2024-Plan-2026',r.headers['Content-Disposition'])
        self.assertEqual(self.get('/api/general/plan/report?year=2025').status_code,404)
        self.assertEqual(self.get('/api/general/plan/report?year=nope').status_code,400)
        self.assertEqual(app.test_client().get('/api/general/plan/report?year=2026').status_code,401)
    def test_14_plan_archive_helper_deduplicates_years(self):
        from plan_archive import all_plans,get_plan
        fixture={'plan':{'year':2027,'test':'latest'},'plan_archive':[{'plan':{'year':2026}},{'plan':{'year':2027,'test':'old'}}]}
        self.assertEqual([p['year'] for p in all_plans(fixture)],[2027,2026]);self.assertEqual(get_plan(fixture,2027)['test'],'latest');self.assertIsNone(get_plan(fixture,2025))

    def test_04_protection_and_opaque_preview(self):
        self.assertEqual(app.test_client().get('/api/general/report').status_code,401)
        r=self.c.options('/api/demo',headers={'Origin':'null','Access-Control-Request-Method':'POST','Access-Control-Request-Headers':'X-CSRF-Token,X-Hauskreis-Preview-Session'})
        self.assertEqual(r.headers['Access-Control-Allow-Origin'],'null')
        r=self.c.get('/api/session',headers={'Origin':'null','X-Hauskreis-Preview-Session':self.token});self.assertEqual(r.json['user']['role'],'admin');self.assertIn('X-Hauskreis-Preview-Session',r.headers['Access-Control-Expose-Headers'])

    def test_15_archive_2022_2023_reconciles_and_is_complete(self):
        g=self.get('/api/state').json['general'];records={r['annual']['year']:r for r in g['annual_archive']}
        for year,total in [(2022,28497092),(2023,28160711)]:
            r=records[year];a=r['annual'];self.assertEqual(a['statement_total_cents'],total)
            self.assertEqual(sum(e['cents'] for e in a['entries']),a['costs_cents'])
            self.assertEqual(a['non_recoverable_cents']+a['recoverable_cents']+a['income_cents'],a['costs_cents'])
            self.assertEqual(a['costs_cents']+a['reserve_net_cents'],total)
            self.assertEqual(sum(e['cents'] for e in a['reserve_paid_entries']),a['reserve_paid_closing_cents'])
            self.assertFalse(r['repairs']['detail_available']);self.assertEqual(r['repairs']['entries'],[])
            self.assertEqual(self.get('/api/general/repairs.csv?year='+str(year)).status_code,409)
        self.assertEqual(records[2023]['annual']['income_cents'],-5445)
        self.assertEqual(next(e['cents'] for e in records[2022]['annual']['entries'] if e['label']=='Rechts-u.Beratungskosten'),-458951)

    def test_16_all_years_and_new_categories_comparable(self):
        g=self.get('/api/state').json['general']
        for record in g['annual_archive']:
            if record['annual']['year'] not in [2022,2023]:continue
            a=record['annual']
            for e in a['entries']:
                r=self.get(f'/api/comparison?view=years&year={a["year"]}&metric={e["metric"]}').json
                self.assertEqual(r['rows'][0]['value_cents'],e['cents'])
        self.assertEqual(self.get('/api/comparison?year=2023&metric=income').json['rows'][0]['value_cents'],-5445)
        rows=self.get('/api/comparison?view=years').json['rows']
        self.assertTrue({2022,2023,2024,2025}.issubset({r['year'] for r in rows}))
        self.assertTrue(all(r['value_cents'] is None for r in self.get('/api/comparison?year=2022&view=units').json['rows']))

    def test_17_new_year_reports_and_no_private_fields(self):
        from pypdf import PdfReader
        for year in [2022,2023]:
            r=self.get('/api/general/report?year='+str(year));self.assertEqual(r.status_code,200)
            text=' '.join(p.extract_text() for p in PdfReader(io.BytesIO(r.data)).pages)
            self.assertIn(str(year),text);self.assertIn('Einzelbuchungen nicht vorgelegt',text)
            self.assertNotRegex(text,r'IBAN\s+DE[0-9]')
            self.assertNotIn('DE74',text)
        self.assertIn('-54,45',text)

if __name__=='__main__':unittest.main(verbosity=2)
