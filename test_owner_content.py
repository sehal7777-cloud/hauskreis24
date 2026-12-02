"""Explicit collaborative owner content rights and read-only management notice strip."""
import io,json,unittest
from pathlib import Path
from werkzeug.security import generate_password_hash
import test_secure_access as base
from test_secure_access import app,db,now
from test_support import synthetic_pdf

class OwnerContentTest(unittest.TestCase):
    get=base.SecureAccessTest.get;post=base.SecureAccessTest.post;start=base.SecureAccessTest.start;login=base.SecureAccessTest.login
    def setUp(self):
        with db() as c:
            for t in ['limits','community_notices','property_allocations','property_records','property_statements','votes','polls','chat_audio','comments','topics']:c.execute('DELETE FROM '+t)
        base.SecureAccessTest.setUp(self)
        with db() as c:c.execute("INSERT INTO users(id,name,email,address,password,role,approved,owner_id,created) VALUES(4,'Other owner','invite@example.test','Test',?,'member',1,2,?)",(generate_password_hash('Testpassword-1234'),now()))
    def upload(self,name='SYNTHETIC.txt',unit=2,cat='annual',content=None):
        return self.c.post('/api/documents',data={'file':(io.BytesIO(content or b'SYNTHETIC owner collaboration file'),name),'unit_id':str(unit),'category':cat,'document_year':'2025'},headers={'X-CSRF-Token':self.csrf},base_url='https://localhost')
    def notice(self,text='SYNTHETIC nächste Versammlung',**kw):return self.post('/api/notices',dict(body=text,**kw))
    def test_01_all_actuals_and_reports_visible(self):
        self.login('member@example.test');s=self.get('/api/state').json
        self.assertEqual({u['id'] for u in s['property']['units']},{1,2});self.assertEqual(s['property']['financials'][0]['unit_id'],2)
        self.assertEqual(self.get('/api/property/units/2/report').status_code,200);self.assertEqual(self.get('/api/comparison?view=units&scope=unit&entity_id=2&year=2025').status_code,200)
    def test_02_member_edits_foreign_actual_financials(self):
        self.login('member@example.test');r=self.post('/api/property/financials',{'unit_id':2,'year':2025,'values':{'annual_costs_cents':'123.45'},'source_label':'SYNTHETIC Original','note':'SYNTHETIC correction'});self.assertEqual(r.status_code,200,r.json)
        with db() as c:self.assertEqual(json.loads(c.execute('SELECT values_json FROM property_financials WHERE unit_id=2 AND year=2025').fetchone()[0])['annual_costs_cents'],12345)
    def test_03_member_edits_comparison_and_adds_year(self):
        self.login('member@example.test');self.assertEqual(self.post('/api/property/years',{'year':2031}).status_code,200)
        self.assertEqual(self.post('/api/comparison/values',{'scope':'unit','entity_id':2,'year':2025,'kind':'actual','metric':'annual_costs','value':'10.00','source_label':'SYNTHETIC','coverage_confirmed':True}).status_code,200)
    def test_04_foreign_plan_values_stay_denied(self):
        self.login('member@example.test');self.assertEqual(self.post('/api/comparison/values',{'scope':'unit','entity_id':2,'year':2027,'kind':'plan','metric':'plan_total','value':'10.00','source_label':'SYNTHETIC','coverage_confirmed':True}).status_code,403)
        self.assertEqual(self.get('/api/comparison?scope=unit&entity_id=2&kind=plan&metric=plan_total').status_code,403)
        text=json.dumps(self.get('/api/state').json);self.assertNotIn('Private test source',text)
    def test_05_foreign_annual_visible_but_cannot_delete(self):
        self.login();r=self.upload();self.assertEqual(r.status_code,200,r.json);did=r.json['id'];self.login('member@example.test');self.assertIn(did,[d['id'] for d in self.get('/api/state').json['documents']]);self.assertEqual(self.get(f'/api/documents/{did}/view').status_code,200);self.assertEqual(self.post(f'/api/documents/{did}/delete',{'confirm':True}).status_code,403)
    def test_06_member_uploads_to_foreign_unit_and_deletes_own_file(self):
        self.login('member@example.test');r=self.upload();self.assertEqual(r.status_code,200,r.json);did=r.json['id'];self.assertEqual(self.post(f'/api/documents/{did}/delete',{'confirm':True}).status_code,200)
    def test_07_foreign_personal_plan_all_read_paths_stay_private(self):
        self.login();r=self.upload('SYNTHETIC-private-plan.pdf',2,'personal_plan',synthetic_pdf('SYNTHETIC PRIVATE PLAN'));self.assertEqual(r.status_code,200,r.json);did=r.json['id'];self.login('member@example.test')
        self.assertNotIn(did,[d['id'] for d in self.get('/api/state').json['documents']])
        for path in [f'/api/documents/{did}/view',f'/api/documents/{did}/download','/api/personal-plans/2/history']:self.assertEqual(self.get(path).status_code,403,path)
        for path,j in [(f'/api/documents/{did}/cost-preview',{}),(f'/api/documents/{did}/cost-confirm',{'reviewed':True,'personal':True}),(f'/api/admin/documents/{did}/edit',{'name':'changed.pdf','document_year':2025})]:self.assertEqual(self.post(path,j).status_code,403,path) if 'cost-confirm' not in path else self.assertEqual(self.post(path,j).status_code,409)
        r=self.get('/api/property/units/2/report');self.assertEqual(r.status_code,200)
        from pypdf import PdfReader
        self.assertNotIn('SYNTHETIC-private-plan', ''.join(p.extract_text() for p in PdfReader(io.BytesIO(r.data)).pages));r.close()
    def test_08_security_and_role_endpoints_stay_admin_only(self):
        self.login('member@example.test')
        for path in ['/api/admin/access','/api/admin/contacts/status','/api/admin/audit.csv']:self.assertEqual(self.get(path).status_code,403,path)
        for path,j in [('/api/settings',{'name':'FORGED'}),('/api/admin/users/4',{'owner_id':1,'can_vote':True}),('/api/admin/access/owners/2',{'email':'forged@example.test','identity_checked':True}),('/api/admin/access/accounts/4/disable',{}),('/api/admin/owners/2/delete',{'confirm':True})]:self.assertEqual(self.post(path,j).status_code,403,path)
        self.assertEqual(self.get('/api/session').json['user']['role'],'member')
    def test_09_no_delete_of_records_or_topics(self):
        self.login('member@example.test');r=self.post('/api/property/records',{'title':'SYNTHETIC','category':'repair','status':'planned','record_date':'2025-01-01','unit_id':2});self.assertEqual(r.status_code,200,r.json);self.assertEqual(self.post('/api/property/records/'+str(r.json['id'])+'/delete',{'confirm':True}).status_code,403)
        tid=self.post('/api/topics',{'title':'SYNTHETIC','body':'SYNTHETIC'}).json['id'];self.assertEqual(self.post(f'/api/topics/{tid}/delete',{'confirm':True}).status_code,403)
    def test_10_notice_owner_create_persists_and_manager_reads_only(self):
        self.login('member@example.test');r=self.notice(event_date='2027-01-15');self.assertEqual(r.status_code,200,r.json);nid=r.json['id'];self.login('management@example.test');item=self.get('/api/notices').json['notices'][0];self.assertEqual((item['id'],item['event_date']),(nid,'2027-01-15'));self.assertFalse(item['can_delete']);self.assertEqual(self.notice().status_code,403);self.assertEqual(self.post(f'/api/notices/{nid}/delete',{'confirm':True}).status_code,403);self.assertEqual(self.get('/api/property/units/2/report').status_code,403)
    def test_11_notice_other_owner_reads_cannot_delete(self):
        self.login('member@example.test');nid=self.notice().json['id'];self.login('invite@example.test');item=self.get('/api/notices').json['notices'][0];self.assertFalse(item['can_delete']);self.assertEqual(self.post(f'/api/notices/{nid}/delete',{'confirm':True}).status_code,403)
    def test_12_notice_author_and_admin_can_delete(self):
        self.login('member@example.test');nid=self.notice().json['id'];self.assertTrue(self.get('/api/notices').json['notices'][0]['can_delete']);self.assertEqual(self.post(f'/api/notices/{nid}/delete',{'confirm':True}).status_code,200);nid=self.notice('SYNTHETIC second').json['id'];self.login();self.assertEqual(self.post(f'/api/notices/{nid}/delete',{'confirm':True}).status_code,200);self.assertFalse(self.get('/api/notices').json['notices'])
    def test_13_notice_ignores_forged_author_and_delete_flag(self):
        self.login('member@example.test');nid=self.notice(author_id=1,author_name='FORGED',can_delete=True).json['id'];item=self.get('/api/notices').json['notices'][0];self.assertEqual((item['author_id'],item['author_name']),(3,'Test member'))
    def test_14_notice_guests_csrf_and_confirmation(self):
        self.assertEqual(self.get('/api/notices').status_code,401);self.login('member@example.test');self.assertEqual(self.c.post('/api/notices',json={'body':'SYNTHETIC'},base_url='https://localhost').status_code,403);nid=self.notice().json['id']
        for confirm in [None,False,1,'true']:self.assertEqual(self.post(f'/api/notices/{nid}/delete',{'confirm':confirm}).status_code,400)
    def test_15_notice_input_validation_and_rate_limit(self):
        self.login('member@example.test')
        for body in ['',None,123,'x'*5001,'bad\x00text']:self.assertEqual(self.post('/api/notices',{'body':body}).status_code,400)
        for event in ['2027-02-30','garbage',5]:self.assertEqual(self.notice(event_date=event).status_code,400)
        for i in range(20):self.assertEqual(self.notice('SYNTHETIC '+str(i)).status_code,200)
        self.assertEqual(self.notice().status_code,400)
    def test_16_notice_pagination_no_entries_lost(self):
        with db() as c:
            for i in range(53):c.execute('INSERT INTO community_notices(body,author_id,author_name,created) VALUES(?,3,?,?)',('SYNTHETIC '+str(i),'Test member',now()))
        self.login('member@example.test');first=self.get('/api/notices').json;second=self.get('/api/notices?before='+str(first['next_before'])).json;self.assertEqual((len(first['notices']),len(second['notices'])),(50,3));self.assertEqual(len({x['id'] for x in first['notices']+second['notices']}),53)
    def test_17_notice_no_body_in_audit(self):
        self.login('member@example.test');nid=self.notice('SYNTHETIC SECRET BODY NOT IN AUDIT').json['id'];self.post(f'/api/notices/{nid}/delete',{'confirm':True})
        with db() as c:self.assertNotIn('SECRET BODY',json.dumps([list(r) for r in c.execute('SELECT * FROM audit')]))
    def test_18_revoked_owner_cannot_write_or_read_notices(self):
        self.login('member@example.test')
        with db() as c:c.execute('UPDATE owner_access SET active=0 WHERE owner_id=1')
        self.assertEqual(self.notice().status_code,401);self.assertEqual(self.get('/api/notices').status_code,401)

    def test_19_malformed_global_personal_plan_never_becomes_shared(self):
        with db() as c:c.execute("INSERT INTO documents(id,name,stored,size,audience,recipients,created,user_id,category) VALUES(999,'MALFORMED-PRIVATE-PLAN.pdf','missing.pdf',12,'all','[3]',?,1,'personal_plan')",(now(),))
        self.login('member@example.test');self.assertNotIn('MALFORMED-PRIVATE-PLAN',json.dumps(self.get('/api/state').json));self.assertEqual(self.get('/api/documents/999/view').status_code,403)
    def test_20_own_plan_stays_available_and_other_party_cannot_delete_it(self):
        self.login('member@example.test');r=self.upload('SYNTHETIC-own-plan.pdf',1,'personal_plan',synthetic_pdf('SYNTHETIC own plan'));self.assertEqual(r.status_code,200,r.json);did=r.json['id'];self.assertEqual(self.get(f'/api/documents/{did}/view').status_code,200);self.login('invite@example.test');self.assertNotIn(did,[d['id'] for d in self.get('/api/state').json['documents']]);self.assertEqual(self.post(f'/api/documents/{did}/delete',{'confirm':True}).status_code,403)

    def test_21_formal_content_requires_complete_admin_verified_register(self):
        from datetime import datetime,timedelta,timezone
        self.login('member@example.test');j={'title':'SYNTHETIC formal','body':'SYNTHETIC Antrag','kind':'formal','deadline':(datetime.now(timezone.utc)+timedelta(days=2)).isoformat(),'attest':True,'register_note':'SYNTHETIC Verzeichnis vollständig geprüft'}
        self.assertEqual(self.post('/api/polls',j).status_code,400)
        with db() as c:
            c.execute('UPDATE owners SET verified=1');c.execute('UPDATE users SET can_vote=1 WHERE id IN (3,4)');c.execute("UPDATE settings SET value='2' WHERE key='expected_owners'")
        try:
            r=self.post('/api/polls',j);self.assertEqual(r.status_code,200,r.json);pid=r.json['id'];self.assertEqual(self.post(f'/api/polls/{pid}/close',{}).status_code,400)
            with db() as c:c.execute("UPDATE polls SET deadline='2020-01-01T00:00:00+00:00' WHERE id=?",(pid,))
            self.assertEqual(self.post(f'/api/polls/{pid}/close',{}).status_code,200)
        finally:
            with db() as c:c.execute("UPDATE settings SET value='67' WHERE key='expected_owners'")

if __name__=='__main__':unittest.main(verbosity=2)
