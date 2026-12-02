"""Neue Vorgabe: Verwaltung nur PDF-Eingang; Jahresprüfung ausschließlich durch Admin."""
import unittest,io
import test_secure_access as base
from test_support import synthetic_pdf
app,db=base.app,base.db

class InvoicePortalTest(unittest.TestCase):
    setUp=base.SecureAccessTest.setUp
    get=base.SecureAccessTest.get
    post=base.SecureAccessTest.post
    start=base.SecureAccessTest.start
    login=base.SecureAccessTest.login
    def upload(self,**changes):
        data={'file':(io.BytesIO(synthetic_pdf()),'SYNTHETIC-invoice.pdf'),'audience':'all','category':'invoice','document_year':'2025','privacy_checked':'on','invoice_total':'125,00','supplier':'SYNTHETIC supplier','invoice_reference':'SYNTHETIC-001'};data.update(changes)
        return self.c.post('/api/documents',data=data,headers={'X-CSRF-Token':self.csrf},base_url='https://localhost')
    def logout(self):self.post('/api/logout',{});self.csrf=self.get('/api/session').json['csrf']
    def invoice(self):
        self.login('management@example.test');r=self.upload();self.assertEqual(r.status_code,200,r.json);return r.json['id']
    def test_01_manager_minimal_state_and_own_only(self):
        did=self.invoice();state=self.get('/api/state').json
        for key in ['polls','topics','members','owners','audit','finance_documents']:self.assertEqual(state[key],[])
        self.assertIsNone(state['general']);self.assertEqual(state['property']['units'],[]);self.assertEqual(state['invoice_hub']['annuals'],[])
        self.assertEqual(state['invoice_hub']['invoices'][0]['amount_cents'],12500);self.assertIsNone(state['invoice_hub']['invoices'][0]['check'])
        response=self.get(f'/api/documents/{did}/view');self.assertEqual(response.status_code,200);response.close()
    def test_02_manager_all_other_routes_denied(self):
        did=self.invoice()
        for path in ['/api/topics','/api/topics/1','/api/evidence','/api/evidence/any/history','/api/comparison','/api/general/report','/api/property/units/1/report','/api/invoices/1/history','/api/admin/access']:
            self.assertEqual(self.get(path).status_code,403,path)
        for path in ['/api/topics','/api/topics/1/comments','/api/topics/1/delete','/api/polls','/api/polls/1/vote',f'/api/documents/{did}/delete',f'/api/invoices/{did}/check',f'/api/documents/{did}/cost-preview','/api/comparison/values','/api/settings']:
            self.assertEqual(self.post(path,{'confirm':True,'body':'SYNTHETIC','title':'SYNTHETIC'}).status_code,403,path)
    def test_03_only_actual_readable_pdf(self):
        self.login('management@example.test')
        for content,name in [(b'Not a PDF','invoice.pdf'),(b'%PDF-1.4\ntruncated','invoice.pdf'),(b'Plaintext','invoice.txt'),(b'PK\x03\x04','invoice.docx')]:
            self.assertEqual(self.upload(file=(io.BytesIO(content),name)).status_code,400)
        self.assertEqual(self.get('/api/state').json['documents'],[])
    def test_04_manager_no_other_categories_or_private_scope(self):
        self.login('management@example.test')
        for changes in [{'category':'report'},{'category':'offer'},{'category':'personal_plan'},{'audience':'unit','unit_id':'1'},{'unit_id':'1'},{'record_id':'1'},{'recipients':'[1]'}]:self.assertEqual(self.upload(**changes).status_code,403,changes)
        for changes in [{'document_year':''},{'document_year':'2500'},{'invoice_total':'1,234'},{'invoice_total':'NaN'},{'privacy_checked':''}]:self.assertEqual(self.upload(**changes).status_code,400,changes)
    def test_05_portal_selection_never_changes_roles(self):
        before=len(self.sent)
        for email,portal in [('management@example.test','owner'),('member@example.test','management'),('admin@example.test','management')]:
            r=self.post('/api/login',{'email':email,'password':'Testpassword-1234','portal':portal});self.assertEqual(r.status_code,400)
        self.assertEqual(len(self.sent),before);self.assertIsNone(self.get('/api/session').json['user'])
        r=self.post('/api/login',{'email':'management@example.test','password':'Testpassword-1234','portal':'management'});self.assertTrue(r.json['otp_required'])
    def checkdata(self,**kw):
        data={'year':2025,'metric':'repairs','invoice_total':'125.00','status':'reviewed','note':'SYNTHETIC: Original und Jahresposition manuell geprüft.','human_checked':True};data.update(kw);return data
    def test_06_admin_check_no_cost_mutation_and_upsert(self):
        did=self.invoice();self.logout();self.login()
        with db() as c:before=[tuple(r) for r in c.execute('SELECT * FROM property_comparison_values')]
        for _ in range(2):self.assertEqual(self.post(f'/api/invoices/{did}/check',self.checkdata()).status_code,200)
        hub=self.get('/api/state').json['invoice_hub'];row=next(r for r in hub['comparisons'] if r['year']==2025 and r['metric']=='repairs');self.assertEqual(row['count'],1);self.assertEqual(row['assigned_cents'],12500)
        with db() as c:self.assertEqual(before,[tuple(r) for r in c.execute('SELECT * FROM property_comparison_values')]);self.assertEqual(c.execute('SELECT count(*) FROM property_financials').fetchone()[0],1)
        self.assertEqual(len(self.get(f'/api/invoices/{did}/history').json['entries']),2)
    def test_07_confirm_year_source_and_note_required(self):
        did=self.invoice();self.logout();self.login()
        for change in [{'human_checked':False},{'human_checked':1},{'year':2024},{'metric':'not-real'},{'status':'paid'},{'note':'short'},{'invoice_total':''}]:self.assertEqual(self.post(f'/api/invoices/{did}/check',self.checkdata(**change)).status_code,400,change)
    def test_08_owners_see_invoice_and_readonly_check(self):
        did=self.invoice();self.logout();self.login();self.post(f'/api/invoices/{did}/check',self.checkdata());self.logout();self.login('member@example.test')
        hub=self.get('/api/state').json['invoice_hub'];self.assertEqual(hub['invoices'][0]['check']['status'],'reviewed');self.assertEqual(self.post(f'/api/invoices/{did}/check',self.checkdata()).status_code,403)
        response=self.get(f'/api/documents/{did}/view');self.assertEqual(response.status_code,200);response.close()
    def test_09_manager_cannot_read_others_or_review_notes(self):
        self.login();foreign=self.upload().json['id'];self.logout();did=self.invoice();self.logout();self.login();self.post(f'/api/invoices/{did}/check',self.checkdata());self.logout();self.login('management@example.test')
        self.assertEqual(self.get(f'/api/documents/{foreign}/view').status_code,403);hub=self.get('/api/state').json['invoice_hub'];self.assertEqual(len(hub['invoices']),1);self.assertEqual(set(hub['invoices'][0]['check']),{'status','updated'})
    def test_10_changed_source_invalidates_old_review(self):
        did=self.invoice();self.logout();self.login();self.post(f'/api/invoices/{did}/check',self.checkdata())
        with db() as c:c.execute("INSERT INTO property_comparison_values(year,scope,entity_id,kind,metric,value_cents,coverage_confirmed,source_label,note,updated) VALUES(2025,'weg',0,'actual','repairs',1,1,'SYNTHETIC','',?)",(base.now(),))
        hub=self.get('/api/state').json['invoice_hub'];self.assertEqual(hub['invoices'][0]['check']['status'],'recheck');row=next(r for r in hub['comparisons'] if r['year']==2025 and r['metric']=='repairs');self.assertEqual(row['count'],0)
        self.logout();self.login('management@example.test');self.assertEqual(self.get('/api/state').json['invoice_hub']['invoices'][0]['check']['status'],'recheck')
    def test_11_delete_removes_check_and_history(self):
        did=self.invoice();self.logout();self.login();self.post(f'/api/invoices/{did}/check',self.checkdata());self.assertEqual(self.post(f'/api/documents/{did}/delete',{'confirm':True}).status_code,200)
        with db() as c:
            for table in ['invoice_intake','invoice_checks','invoice_check_history']:self.assertEqual(c.execute(f'SELECT count(*) FROM {table} WHERE document_id=?',(did,)).fetchone()[0],0)
    def test_12_new_confirmed_year_supported_no_guessing(self):
        self.login();did=self.upload(document_year='2028').json['id'];self.assertEqual(self.post(f'/api/invoices/{did}/check',self.checkdata(year=2028)).status_code,400)
        with db() as c:c.execute("INSERT INTO property_comparison_values(year,scope,entity_id,kind,metric,value_cents,coverage_confirmed,source_label,note,updated) VALUES(2028,'weg',0,'actual','repairs',100000,1,'SYNTHETIC','',?)",(base.now(),))
        self.assertEqual(self.post(f'/api/invoices/{did}/check',self.checkdata(year=2028)).status_code,200)
    def test_13_guest_and_csrf_denied(self):
        guest=app.test_client();token=guest.get('/api/session',base_url='https://localhost').json['csrf'];self.assertEqual(guest.post('/api/invoices/1/check',json=self.checkdata(),headers={'X-CSRF-Token':token},base_url='https://localhost').status_code,401)
        self.login();self.assertEqual(self.c.post('/api/invoices/1/check',json=self.checkdata(),base_url='https://localhost').status_code,403)
    def test_14_duplicate_upload_one_document(self):
        self.login('management@example.test');content=synthetic_pdf();self.assertEqual(self.upload(file=(io.BytesIO(content),'one.pdf')).status_code,200);self.assertEqual(self.upload(file=(io.BytesIO(content),'two.pdf')).status_code,409)
        self.assertEqual(len(self.get('/api/state').json['invoice_hub']['invoices']),1)

if __name__=='__main__':unittest.main(verbosity=2)
