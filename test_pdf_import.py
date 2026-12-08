"""Nur synthetische PDFs und temporaere Konten; kein Versand, keine Originaldaten."""
import os,tempfile,unittest,json,hashlib,time
from pathlib import Path
TEMP=tempfile.TemporaryDirectory();os.environ.update(DATA_DIR=TEMP.name,APP_PREVIEW='0',SECRET_KEY='synthetic-pdf-import-tests-only-0123456789abcdef')
from app import app,db,now,UPLOAD
from test_support import isolate_legacy_auth
from werkzeug.security import generate_password_hash
from reportlab.pdfgen import canvas
from pdf_cost_parser import parse_pages,parse_pdf
isolate_legacy_auth(app)

ACTUAL='''1. Hausgeldabrechnung
Abrechnungszeitraum 01.01.2025 bis 31.12.2025
Wohnung 1
Abrechnungsposition     Gesamt     Ihr Anteil
Nicht zur Umlage auf evtl. Bewohner bestimmte Kosten
10,    Reparaturen     Eigentumsanteil     100,00 EUR     10,00 EUR
20,    Verwaltervergütung     Einheiten     200,00 EUR     20,00 EUR
Zwischensumme nicht umlagefähige Kosten:     300,00 EUR     30,00 EUR
Zur Umlage auf Bewohner bestimmte Kosten
30,    Hausmeister-/Gartenpflege     Eigentumsanteil     300,00 EUR     30,00 EUR
40,    Heiz- und Wasserkosten     Ext. Heizkosten     400,00 EUR     40,00 EUR
Zwischensumme umlagefähige Kosten:     700,00 EUR     70,00 EUR
Erhaltungsrücklage
50,    Zuführung lt. Wirtschaftsplan     100,00 EUR     10,00 EUR
60,    Entnahmen     -20,00 EUR     -2,00 EUR
Abrechnungssumme:     1.080,00 EUR     108,00 EUR
2. Entwicklung der Erhaltungsrücklagen
Ruecklage     999.999,00 EUR     99.999,00 EUR
'''
PLAN='''Wirtschaftsplan für das Wirtschaftsjahr 01.01.2027 bis 31.12.2027
Erstellt 01.12.2026
Wohnung 1
Abrechnungsposten     Gesamt     Ihr Anteil
Nicht zur Umlage auf Bewohner bestimmte Kosten
Reparaturen     MEA     100,00 EUR     10,00 EUR
Verwaltervergütung     MEA     200,00 EUR     20,00 EUR
Zur Umlage auf Bewohner bestimmte Kosten
Hausmeister-/Gartenpflege     MEA     300,00 EUR     30,00 EUR
Rücklagen
Rücklagen     MEA     100,00 EUR     10,00 EUR
Gesamtausgaben WEG - sonstige Einnahmen + Zuführungen Erhaltungsrücklagen:     700,00 EUR
Summe Ausgaben - sonstige Einnahmen + Rücklagen (Ihr Anteil):     70,00 EUR
'''

def make_pdf(path,text):
    c=canvas.Canvas(str(path));t=c.beginText(20,820);t.setFont('Courier',7)
    for line in text.splitlines():t.textLine(line)
    c.drawText(t);c.save()

class ParserTests(unittest.TestCase):
    def test_actual(self):
        p=parse_pages([ACTUAL]);self.assertTrue(p['ready'],p['errors']);self.assertEqual(p['year'],2025)
        rows={r['metric']:r for r in p['rows']};self.assertEqual(rows['annual_costs']['total'],108000);self.assertEqual(rows['annual_costs']['share'],10800);self.assertEqual(rows['operating_costs']['total'],100000);self.assertEqual(rows['heating']['share'],4000)
    def test_plan_year_and_separation(self):
        p=parse_pages([PLAN]);self.assertTrue(p['ready'],p['errors']);self.assertEqual(p['year'],2027);self.assertTrue(all(r['metric'].startswith('plan_') for r in p['rows']))
    def test_missing_not_zero(self):
        p=parse_pages([ACTUAL.replace('60,    Entnahmen     -20,00 EUR     -2,00 EUR','')]);self.assertFalse(p['ready'])
    def test_unknown_and_duplicate_block(self):
        for text in [ACTUAL.replace('Reparaturen','Unbekannte Kosten'),ACTUAL.replace('10,    Reparaturen','10,    Verwaltervergütung')]:self.assertFalse(parse_pages([text])['ready'])
    def test_checksum_and_unsupported(self):
        for text in [ACTUAL.replace('1.080,00','1.090,00'),ACTUAL.replace('108,00','109,00'),'Heizkostenabrechnung 2025 Gesamt Ihr Anteil 1.000,00 EUR','']:
            self.assertFalse(parse_pages([text])['ready'])
    def test_income_block_strict_checksum_and_negative_credit(self):
        source=ACTUAL.replace('Erhaltungsrücklage\n50,','Erträge\nErlöse Zigarettenautomat     MEA     -10,00 EUR     -1,00 EUR\nZwischensumme Erträge:     -10,00 EUR     -1,00 EUR\nErhaltungsrücklage\n50,').replace('1.080,00 EUR     108,00 EUR','1.070,00 EUR     107,00 EUR')
        p=parse_pages([source]);self.assertTrue(p['ready'],p['errors']);self.assertEqual(next(r['total'] for r in p['rows'] if r['metric']=='income'),-1000)
        self.assertFalse(parse_pages([source.replace('Zwischensumme Erträge:     -10,00','Zwischensumme Erträge:     -11,00')])['ready'])
        self.assertFalse(parse_pages([source.replace('Erlöse Zigarettenautomat','Unbekannter Ertrag')])['ready'])
        self.assertFalse(parse_pages([source.replace('Zwischensumme Erträge:     -10,00 EUR     -1,00 EUR','')])['ready'])

    def test_pdf_engine(self):
        p=Path(TEMP.name)/'engine.pdf';make_pdf(p,ACTUAL);self.assertTrue(parse_pdf(p)['ready'])

class ImportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with db() as c:
            c.execute("INSERT INTO owners(id,label,address,house,units,verified) VALUES(1,'Test','Test','Test','1',1)")
            for i,role,oid in [(1,'admin',None),(2,'member',1),(3,'management',None)]:
                c.execute('INSERT INTO users(id,name,email,address,password,role,approved,owner_id,created) VALUES(?,?,?,?,?,?,1,?,?)',(i,'Test',role+'@example.test','Test',generate_password_hash('SyntheticPassword123!'),role,oid,now()))
            c.execute("INSERT INTO property_units(id,code,house,kind,created) VALUES(100,'Testhaus','Testhaus','house',?)",(now(),))
            for uid,oid in [(1,1),(2,None)]:c.execute("INSERT INTO property_units(id,code,house,kind,parent_id,owner_id,unit_number,created) VALUES(?,?,?,'unit',100,?,?,?)",(uid,'Wohnung '+str(uid),'Testhaus',oid,uid,now()))
    def setUp(self):
        with db() as c:
            for table in ['document_fingerprints','document_removals','documents','pdf_import_drafts','pdf_import_sources','pdf_import_history','property_comparison_values','property_financials','property_years','limits']:c.execute('DELETE FROM '+table)
        self.c=app.test_client();self.csrf=self.get('/api/session').json['csrf'];self.login('admin')
        self.did=self.document(ACTUAL)
    def document(self,text,unit=None):
        name='synthetic-'+str(time.time_ns())+'.pdf';make_pdf(UPLOAD/name,text)
        with db() as c:return c.execute('INSERT INTO documents(name,stored,size,audience,recipients,created,user_id,unit_id) VALUES(?,?,?,?,?,?,1,?)',('SYNTHETIC-PRIVATE-FILENAME.pdf',name,(UPLOAD/name).stat().st_size,'selected','[1]',now(),unit)).lastrowid
    def get(self,path):return self.c.get(path,base_url='https://localhost')
    def post(self,path,j):return self.c.post(path,json=j,base_url='https://localhost',headers={'X-CSRF-Token':self.csrf})
    def login(self,role):self.post('/api/login',{'email':role+'@example.test','password':'SyntheticPassword123!'});self.csrf=self.get('/api/session').json['csrf']
    def preview(self):
        r=self.post(f'/api/documents/{self.did}/cost-preview',{});self.assertEqual(r.status_code,200,r.data);self.assertTrue(r.json['ready'],r.json);return r.json
    def confirm(self,p,**kw):
        j={'token':p['token'],'community':True,'personal':True,'reviewed':True};j.update(kw);return self.post(f'/api/documents/{self.did}/cost-confirm',j)
    def test_confirm_financials_compare_and_privacy(self):
        p=self.preview();self.assertNotIn('SYNTHETIC-PRIVATE-FILENAME',json.dumps(p));r=self.confirm(p);self.assertEqual(r.status_code,200,r.data)
        with db() as c:
            f=json.loads(c.execute('SELECT values_json FROM property_financials').fetchone()[0]);self.assertEqual(f['annual_costs_cents'],10800);self.assertNotIn('advance_ist_cents',f)
            self.assertEqual(c.execute('SELECT count(*) FROM documents').fetchone()[0],1)
            self.assertEqual(c.execute('SELECT count(*) FROM pdf_import_sources').fetchone()[0],r.json['rows_count'])
        self.login('member');r=self.get('/api/comparison?year=2025').json;self.assertEqual(r['rows'][0]['value_cents'],108000)
        s=self.get('/api/state').json;self.assertEqual(len(s['documents']),1);self.assertIn('SYNTHETIC-PRIVATE-FILENAME',json.dumps(s))
        self.assertEqual(self.get(f'/api/documents/{self.did}/view').status_code,200)
        self.assertEqual(self.get('/api/comparison?view=units&year=2025').json['rows'][0]['value_cents'],10800)
        self.assertEqual(self.get('/api/comparison?view=buildings&year=2025').json['rows'][0]['value_cents'],None)
    def test_idempotence_and_no_summing(self):
        p=self.preview();self.assertEqual(self.confirm(p).status_code,200);self.assertEqual(self.confirm(p).status_code,409)
        p=self.preview();self.assertEqual(self.confirm(p).status_code,200)
        with db() as c:self.assertEqual(c.execute("SELECT value_cents FROM property_comparison_values WHERE scope='weg' AND metric='annual_costs'").fetchone()[0],108000)
    def test_no_review_and_no_target(self):
        p=self.preview();self.assertEqual(self.confirm(p,reviewed=False).status_code,400);self.assertEqual(self.confirm(p,community=False,personal=False).status_code,400)
        with db() as c:self.assertEqual(c.execute('SELECT count(*) FROM property_comparison_values').fetchone()[0],0)
    def test_private_only(self):
        self.assertEqual(self.confirm(self.preview(),community=False).status_code,200)
        with db() as c:self.assertEqual(c.execute("SELECT count(*) FROM property_comparison_values WHERE scope='weg'").fetchone()[0],0)
    def test_roles_and_csrf(self):
        self.login('member');self.assertEqual(self.post(f'/api/documents/{self.did}/cost-preview',{}).status_code,200);self.assertEqual(self.post(f'/api/documents/{self.did}/cost-confirm',{}).status_code,400)
        for role in ['management']:
            self.login(role);self.assertEqual(self.post(f'/api/documents/{self.did}/cost-preview',{}).status_code,403);self.assertEqual(self.post(f'/api/documents/{self.did}/cost-confirm',{}).status_code,403)
        self.login('admin');self.assertEqual(self.c.post(f'/api/documents/{self.did}/cost-preview',json={},base_url='https://localhost').status_code,403)
    def test_conflicts_and_stale(self):
        p=self.preview()
        with db() as c:c.execute("INSERT INTO property_comparison_values(year,scope,entity_id,kind,metric,value_cents,coverage_confirmed,source_label,note,updated) VALUES(2025,'weg',0,'actual','annual_costs',999,1,'Test','',?)",(now(),))
        self.assertEqual(self.confirm(p).status_code,409)
        p=self.preview();self.assertEqual(self.confirm(p).status_code,409);self.assertEqual(self.confirm(p,replace_existing=True).status_code,200)
    def test_file_change_and_expiry(self):
        p=self.preview()
        with db() as c:c.execute('UPDATE pdf_import_drafts SET expires=0')
        self.assertEqual(self.confirm(p).status_code,409)
        p=self.preview()
        with db() as c:d=c.execute('SELECT stored FROM documents WHERE id=?',(self.did,)).fetchone()
        with (UPLOAD/d[0]).open('ab') as f:f.write(b'changed')
        self.assertEqual(self.confirm(p).status_code,409)
    def test_unit_mismatch(self):
        with db() as c:c.execute('UPDATE documents SET unit_id=2 WHERE id=?',(self.did,))
        p=self.preview();self.assertIsNone(p['unit']);self.assertEqual(self.confirm(p).status_code,400);self.assertEqual(self.confirm(p,personal=False).status_code,200)
    def test_plan_not_financial_actual(self):
        self.did=self.document(PLAN);p=self.preview();self.assertEqual(self.confirm(p).status_code,200)
        with db() as c:self.assertEqual(c.execute('SELECT count(*) FROM property_financials').fetchone()[0],0)
    def test_manual_edit_revokes_public_import(self):
        self.assertEqual(self.confirm(self.preview()).status_code,200)
        self.assertEqual(self.post('/api/comparison/values',{'year':2025,'scope':'weg','kind':'actual','metric':'annual_costs','value':'1.00','source_label':'PRIVATE','coverage_confirmed':True}).status_code,200)
        self.login('member');self.assertIn('PRIVATE',json.dumps(self.get('/api/state').json))

    def test_several_actual_uploads_years_compare_without_loss(self):
        import io
        values={}
        for year in [2022,2023,2026]:
            path=Path(TEMP.name)/('multi-'+str(year)+'.pdf');make_pdf(path,ACTUAL.replace('2025',str(year)))
            r=self.c.post('/api/documents',data={'file':(io.BytesIO(path.read_bytes()),'year-'+str(year)+'.pdf'),'audience':'all','privacy_checked':'on','category':'report','document_year':str(year)},headers={'X-CSRF-Token':self.csrf},base_url='https://localhost')
            self.assertEqual(r.status_code,200,r.data);self.did=r.json['id'];self.assertTrue(r.json['needs_finance_review'])
            self.assertEqual(self.confirm(self.preview(),personal=False).status_code,200)
            self.assertEqual(self.get('/api/state').status_code,200)
            values[year]=108000
        result=self.get('/api/comparison?view=years&scope=weg&kind=actual&metric=annual_costs').json
        actual={r['year']:r['value_cents'] for r in result['rows']}
        for year,value in values.items():self.assertEqual(actual[year],value)
        with db() as c:self.assertEqual(c.execute('SELECT count(*) FROM documents').fetchone()[0],4)

    def test_import_timeout_releases_lock_and_existing_documents_survive(self):
        from unittest.mock import patch
        import subprocess
        with patch('pdf_import_module.subprocess.run',side_effect=subprocess.TimeoutExpired('SYNTHETIC',25)):
            r=self.post(f'/api/documents/{self.did}/cost-preview',{});self.assertEqual(r.status_code,200);self.assertFalse(r.json['ready'])
        self.assertEqual(self.get('/api/state').status_code,200)
        self.assertTrue(self.preview()['ready'])

    def test_busy_parser_does_not_block_state_or_queue_more_parsers(self):
        from pdf_import_module import _LOCK
        self.assertTrue(_LOCK.acquire(blocking=False))
        try:
            self.assertEqual(self.post(f'/api/documents/{self.did}/cost-preview',{}).status_code,429)
            self.assertEqual(self.get('/api/state').status_code,200)
        finally:_LOCK.release()
        self.assertTrue(self.preview()['ready'])

    def test_existing_manifest_documents_not_rehashed_on_refresh(self):
        from unittest.mock import patch
        manifest=Path(TEMP.name)/'private_documents.json';stored='a'*48+'.pdf'
        original=UPLOAD/stored;make_pdf(original,ACTUAL)
        sha=hashlib.sha256(original.read_bytes()).hexdigest()
        manifest.write_text(json.dumps([dict(stored=stored,sha256=sha,name='synthetic-legacy.pdf',year=2025)]))
        try:
            self.assertEqual(self.get('/api/state').status_code,200)
            read_bytes=Path.read_bytes
            def checked_read(path):
                if path==original:raise AssertionError('Existing source must not be rehashed')
                return read_bytes(path)
            with patch.object(Path,'read_bytes',checked_read):
                for _ in range(3):self.assertEqual(self.get('/api/state').status_code,200)
            with db() as c:self.assertEqual(c.execute('SELECT count(*) FROM documents WHERE stored=?',(stored,)).fetchone()[0],1)
        finally:manifest.unlink(missing_ok=True)

    def test_unregistered_manifest_source_still_requires_hash(self):
        manifest=Path(TEMP.name)/'private_documents.json';stored='b'*48+'.pdf';make_pdf(UPLOAD/stored,ACTUAL)
        manifest.write_text(json.dumps([dict(stored=stored,sha256='0'*64,name='invalid-source.pdf',year=2025)]))
        try:
            self.assertEqual(self.get('/api/state').status_code,200)
            with db() as c:self.assertIsNone(c.execute('SELECT id FROM documents WHERE stored=?',(stored,)).fetchone())
        finally:manifest.unlink(missing_ok=True)

    def test_restart_fingerprints_skip_already_indexed_files(self):
        from unittest.mock import patch
        from flask import Flask
        from document_control import install_document_control
        # First pass builds missing indexes, next startup must not read those PDFs again.
        install_document_control(Flask('synthetic-first'),db,lambda *a:lambda f:f,lambda *a:None,now,UPLOAD)
        with patch('document_control.hashlib.sha256',side_effect=AssertionError('Already indexed source re-read')):
            install_document_control(Flask('synthetic-next'),db,lambda *a:lambda f:f,lambda *a:None,now,UPLOAD)

if __name__=='__main__':unittest.main(verbosity=2)
