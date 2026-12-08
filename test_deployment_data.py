"""Geschuetzter Erststart mit mitgelieferten anonymisierten Finanzdaten."""
import os,tempfile,json,unittest
from pathlib import Path
TMP=tempfile.TemporaryDirectory();os.environ.update(DATA_DIR=TMP.name,APP_PREVIEW='0',SECRET_KEY='synthetic-release-fallback-only-0123456789abcdef')
from app import app,db,now,general_state
from test_support import isolate_legacy_auth
from werkzeug.security import generate_password_hash
isolate_legacy_auth(app)

class DeploymentDataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with db() as c:
            for uid,role in [(1,'admin'),(2,'member')]:c.execute('INSERT INTO users(id,name,email,address,password,role,approved,created) VALUES(?,?,?,?,?,?,1,?)',(uid,'Test',role+'@example.test','Test',generate_password_hash('SyntheticPassword123!'),role,now()))
    def setUp(self):
        for name in ['weg_general.json','maintenance_archive.json']:Path(TMP.name,name).unlink(missing_ok=True)
        with db() as c:c.execute('DELETE FROM limits')
        self.c=app.test_client();self.csrf=self.get('/api/session').json['csrf']
    def get(self,path):return self.c.get(path,base_url='https://localhost')
    def post(self,path,j):return self.c.post(path,json=j,headers={'X-CSRF-Token':self.csrf},base_url='https://localhost')
    def login(self,role='admin'):
        self.post('/api/login',{'email':role+'@example.test','password':'SyntheticPassword123!'});self.csrf=self.get('/api/session').json['csrf']
    def test_baseline_without_data_copy(self):
        self.login();s=self.get('/api/state').json;g=s['general']
        self.assertEqual(g['annual']['year'],2025);self.assertEqual(g['annual']['costs_cents'],36383724)
        self.assertEqual(g['annual_archive'][0]['annual']['costs_cents'],45559258)
        self.assertEqual((g['repairs']['count'],g['annual_archive'][0]['repairs']['count']),(48,46))
        self.assertEqual(len(s['evidence']['entries']),107)
        self.assertEqual((s['housing_structure']['status'],s['housing_structure']['houses'],s['housing_structure']['units']),('ready',9,72))
        self.assertEqual(sum(u['kind']=='house' for u in s['property']['units']),9)
        self.assertFalse(Path(TMP.name,'weg_general.json').exists())
    def test_no_personal_sources_or_owners(self):
        self.login('member');s=self.get('/api/state').json
        self.assertEqual(s['owners'],[]);self.assertEqual(s['finance_documents'],[])
        text=json.dumps(s['general']);self.assertNotIn('own_share',text);self.assertNotIn('owner_id',text)
        for key in ['annual','plan']:self.assertTrue(all(e.get('metric') for e in s['general'][key]['entries']))
    def test_local_general_has_priority_and_not_overwritten(self):
        value={'annual':{'year':2030,'entries':[]},'plan':{'year':2032,'entries':[]},'unit_count':72}
        p=Path(TMP.name,'weg_general.json');p.write_text(json.dumps(value));before=p.read_bytes()
        self.assertEqual(general_state()['annual']['year'],2030);self.assertEqual(p.read_bytes(),before)
    def test_supplement_keeps_local_year_and_file_unchanged(self):
        value=general_state();row=next(r for r in value['annual_archive'] if r['annual']['year']==2022);row['annual']['statement_total_cents']=12345
        p=Path(TMP.name,'weg_general.json');p.write_text(json.dumps(value));before=p.read_bytes()
        result=general_state();self.assertEqual(next(r for r in result['annual_archive'] if r['annual']['year']==2022)['annual']['statement_total_cents'],12345)
        self.assertEqual(sum(r['annual']['year']==2022 for r in result['annual_archive']),1);self.assertEqual(p.read_bytes(),before)
    def test_supplement_not_mixed_into_unrelated_local_dataset(self):
        value={'unit_count':4,'annual':{'year':2030,'entries':[]},'plan':{'year':2032,'entries':[]}}
        Path(TMP.name,'weg_general.json').write_text(json.dumps(value));result=general_state();self.assertNotIn('annual_archive',result)

    def test_local_ledger_has_priority(self):
        value={'entries':[],'note':'Synthetischer lokaler Quellstand'};Path(TMP.name,'maintenance_archive.json').write_text(json.dumps(value))
        self.login();self.assertEqual(self.get('/api/state').json['evidence']['entries'],[])
    def test_unauthenticated_no_finances(self):
        self.assertEqual(self.get('/api/state').status_code,401);self.assertEqual(self.get('/api/general/report').status_code,401)
    def test_reports_and_comparison_ready(self):
        self.login();self.assertEqual(self.get('/api/general/report?year=2024&plan_year=2026').status_code,200)
        result=self.get('/api/comparison?view=years&scope=weg&kind=actual&metric=cost_caretaker').json
        self.assertEqual({r['year']:r['value_cents'] for r in result['rows'] if r['value_cents'] is not None},{2022:3538448,2023:2797303,2024:2697064,2025:5191057})
    def test_docker_includes_released_archives(self):
        text=Path(__file__).with_name('Dockerfile').read_text();self.assertIn('freigegebene_daten ./freigegebene_daten',text);self.assertIn('invoice_portal.py',text)

if __name__=='__main__':unittest.main(verbosity=2)
