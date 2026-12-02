"""Synthetic owner/year plan revision tests. No production data or financial mutation."""
import io,json,time,unittest
from flask import Flask
import test_secure_access as fixture
from test_secure_access import app,db,now,TMP
from pathlib import Path
from test_support import synthetic_pdf
from personal_plan_module import install_personal_plans
class PersonalPlansTest(unittest.TestCase):
    get=fixture.SecureAccessTest.get;post=fixture.SecureAccessTest.post;start=fixture.SecureAccessTest.start;login=fixture.SecureAccessTest.login
    def setUp(self):
        with db() as c:
            for t in ['personal_plan_previews','personal_plan_revisions','limits','retired_owners']:c.execute('DELETE FROM '+t)
        fixture.SecureAccessTest.setUp(self);self.login('member@example.test')
    def preview(self,year=2027,unit=1,content=None,name='SYNTHETIC-plan.pdf'):
        return self.c.post('/api/personal-plans/preview',data={'unit_id':str(unit),'year':str(year),'file':(io.BytesIO(content if content is not None else synthetic_pdf('SYNTHETIC plan')),name)},headers={'X-CSRF-Token':self.csrf},base_url='https://localhost')
    def commit(self,r,**kw):return self.post('/api/personal-plans/commit',dict(token=r.json['token'],confirm=True,**kw))
    def save(self,year=2027,unit=1):
        r=self.preview(year,unit);self.assertEqual(r.status_code,200,r.json);r=self.commit(r,replace_confirm=True);self.assertEqual(r.status_code,200,r.json);return r.json['id']
    def test_first_own_year_is_private_and_values_unchanged(self):
        r=self.preview();self.assertEqual(r.status_code,200,r.json);self.assertFalse(r.json['replaces'])
        with db() as c:self.assertEqual(c.execute('SELECT count(*) FROM documents').fetchone()[0],0)
        r=self.commit(r);self.assertEqual(r.status_code,200,r.json)
        with db() as c:
            d=c.execute('SELECT * FROM documents').fetchone();self.assertEqual(d['audience'],'unit');self.assertEqual(d['document_year'],2027);self.assertEqual(json.loads(d['recipients']),[3]);self.assertEqual(c.execute('SELECT count(*) FROM property_comparison_values WHERE kind=? AND scope="unit" AND entity_id=1',('plan',)).fetchone()[0],0)
        self.assertEqual(len(self.sent),1)
    def test_same_year_replace_needs_extra_confirmation_and_keeps_other_year(self):
        a=self.save(2026);b=self.save(2027);r=self.preview(2027);self.assertEqual([x['id'] for x in r.json['replaces']],[b]);self.assertEqual(self.commit(r).status_code,400);out=self.commit(r,replace_confirm=True);self.assertEqual(out.status_code,200,out.json);self.assertEqual(out.json['replaced'],1)
        visible=[d['id'] for d in self.get('/api/state').json['documents']];self.assertIn(a,visible);self.assertIn(out.json['id'],visible);self.assertNotIn(b,visible)
        self.assertEqual(self.get(f'/api/documents/{b}/download').status_code,200);history=self.get('/api/personal-plans/1/history').json['documents'];self.assertEqual([x['id'] for x in history],[b])
    def test_identical_current_pdf_is_noop_and_cross_year_duplicate_blocked(self):
        content=synthetic_pdf();r=self.preview(content=content);self.commit(r);r=self.preview(content=content);self.assertEqual(r.status_code,200);self.assertTrue(r.json['duplicate']);self.assertEqual(self.preview(year=2028,content=content).status_code,409)
        with db() as c:self.assertEqual(c.execute('SELECT count(*) FROM documents').fetchone()[0],1)
    def test_other_units_guests_management_and_csrf_denied(self):
        self.assertEqual(self.preview(unit=2).status_code,403);r=self.preview();self.assertEqual(self.c.post('/api/personal-plans/commit',json={'token':r.json['token'],'confirm':True},base_url='https://localhost').status_code,403)
        self.assertEqual(self.get('/api/personal-plans/2/history').status_code,403);self.login('management@example.test');self.assertEqual(self.preview().status_code,403);self.assertEqual(self.get('/api/personal-plans/1/history').status_code,403)
        self.assertEqual(self.get('/api/personal-plans/1/history',app.test_client()).status_code,401)
    def test_year_required_pdf_validation_size_and_house_rejected(self):
        for yr in ['',1899,2201,'bad']:self.assertEqual(self.preview(year=yr).status_code,400)
        for data,name in [(b'bad','wrong.pdf'),(b'%PDF-fake','fake.pdf'),(b'x','fake.txt'),(b'%PDF-'+b'x'*(15*1024*1024),'huge.pdf')]:self.assertIn(self.preview(content=data,name=name).status_code,[400,413])
        with db() as c:c.execute("UPDATE property_units SET kind='house' WHERE id=1")
        self.assertEqual(self.preview().status_code,400)
    def test_stale_plan_or_owner_assignment_cannot_be_replaced(self):
        self.save();r=self.preview()
        with db() as c:c.execute("UPDATE documents SET name='SYNTHETIC changed.pdf'")
        self.assertEqual(self.commit(r,replace_confirm=True).status_code,409)
        r=self.preview()
        with db() as c:c.execute('UPDATE property_units SET owner_id=2 WHERE id=1')
        self.assertEqual(self.commit(r,replace_confirm=True).status_code,403)
    def test_draft_one_use_expiry_and_latest_upload_only(self):
        r=self.preview();self.assertEqual(self.post('/api/personal-plans/commit',{'token':r.json['token']}).status_code,400);self.assertEqual(self.commit(r).status_code,200);self.assertEqual(self.commit(r).status_code,409)
        a=self.preview();b=self.preview();self.assertEqual(self.commit(a,replace_confirm=True).status_code,409)
        with db() as c:c.execute('UPDATE personal_plan_previews SET expires=?',(time.time()-1,))
        self.assertEqual(self.commit(b,replace_confirm=True).status_code,409)
    def test_generic_upload_cannot_bypass_same_year_replace(self):
        self.save();r=self.c.post('/api/documents',data={'file':(io.BytesIO(synthetic_pdf()),'SYNTHETIC.pdf'),'unit_id':'1','document_year':'2027','category':'personal_plan','audience':'all','replace_confirm':'on'},headers={'X-CSRF-Token':self.csrf},base_url='https://localhost');self.assertEqual(r.status_code,409)
    def test_admin_may_manage_but_never_share_plan_with_all(self):
        self.login();did=self.save(unit=2)
        with db() as c:self.assertEqual(c.execute('SELECT audience,recipients FROM documents WHERE id=?',(did,)).fetchone()[:],('unit','[]'))
        self.login('member@example.test');self.assertEqual(self.get(f'/api/documents/{did}/view').status_code,403)
    def test_archive_cannot_reimport_figures_or_collide_on_year_edit(self):
        self.login();old=self.save();self.save();other=self.save(2028)
        self.assertEqual(self.post(f'/api/documents/{old}/cost-preview',{}).status_code,409)
        self.assertEqual(self.post(f'/api/admin/documents/{other}/edit',{'name':'SYNTHETIC.pdf','document_year':2027}).status_code,409)
        self.assertEqual(self.post(f'/api/admin/documents/{old}/edit',{'name':'SYNTHETIC.pdf','document_year':2026}).status_code,409)
    def test_previews_encrypted_cleared_after_commit_and_account_retirement(self):
        r=self.preview()
        with db() as c:self.assertNotIn('SYNTHETIC-plan',c.execute('SELECT payload FROM personal_plan_previews').fetchone()[0])
        self.commit(r)
        with db() as c:self.assertEqual(c.execute('SELECT payload FROM personal_plan_previews').fetchone()[0],'')
        self.preview()
        with db() as c:c.execute('INSERT INTO retired_owners VALUES(?,?,?)',(1,now(),1));self.assertEqual(c.execute('SELECT count(*) FROM personal_plan_previews WHERE user_id=3').fetchone()[0],0)
    def test_current_document_deletion_does_not_reactivate_archive(self):
        old=self.save();new=self.save();self.assertEqual(self.post(f'/api/documents/{new}/delete',{'confirm':True}).status_code,200);self.assertEqual([d for d in self.get('/api/state').json['documents'] if d['category']=='personal_plan'],[]);self.assertEqual(len(self.get('/api/personal-plans/1/history').json['documents']),1)
    def test_previous_owner_hidden_documents_cannot_be_claimed(self):
        did=self.save()
        with db() as c:c.execute("UPDATE documents SET recipients='[]' WHERE id=?",(did,))
        self.assertEqual(self.preview().status_code,409)
    def test_legacy_multiple_same_year_replaced_together_only_after_review(self):
        a=self.save();b=self.save(2028)
        with db() as c:c.execute('UPDATE documents SET document_year=2027 WHERE id=?',(b,))
        r=self.preview();self.assertEqual(len(r.json['replaces']),2);self.assertEqual(self.commit(r).status_code,400);self.assertEqual(self.commit(r,replace_confirm=True).json['replaced'],2)
        self.assertEqual(len(self.get('/api/personal-plans/1/history').json['documents']),2)
    def test_new_year_starts_without_automatically_replacing_old_year(self):
        self.save(2027);r=self.preview(2028);self.assertEqual(r.json['replaces'],[]);self.assertEqual(self.commit(r).json['replaced'],0)
    def test_replacement_invalidates_old_pending_finance_preview_without_changing_values(self):
        old=self.save()
        with db() as c:
            c.execute("INSERT INTO property_comparison_values(year,scope,entity_id,kind,metric,value_cents,coverage_confirmed,source_label,note,updated) VALUES(2027,'unit',1,'plan','plan_total',123456,1,'SYNTHETIC old source','',?)",(now(),))
            c.execute("INSERT INTO pdf_import_sources VALUES(2027,'unit',1,'plan','plan_total',?,'SYNTHETIC-hash',1,0,?)",(old,now()))
            c.execute('INSERT INTO pdf_import_drafts(token,user_id,document_id,sha256,payload,snapshot,expires,used) VALUES(?,?,?,?,?,?,?,0)',('SYNTHETIC-draft',1,old,'synthetic-hash','{}','{}',time.time()+1000))
        self.save()
        with db() as c:
            self.assertEqual(c.execute("SELECT value_cents FROM property_comparison_values WHERE scope='unit' AND entity_id=1 AND metric='plan_total'").fetchone()[0],123456)
            self.assertEqual(c.execute("SELECT coverage_confirmed FROM property_comparison_values WHERE scope='unit' AND entity_id=1 AND metric='plan_total'").fetchone()[0],0)
            self.assertEqual(c.execute("SELECT used FROM pdf_import_drafts WHERE token='SYNTHETIC-draft'").fetchone()[0],1)
    def test_failed_commit_leaves_no_half_saved_file(self):
        from unittest.mock import patch
        r=self.preview();directory=Path(TMP.name)/'uploads';before=set(directory.iterdir())
        with patch('pathlib.Path.chmod',side_effect=OSError('SYNTHETIC disk failure')):self.assertEqual(self.commit(r).status_code,500)
        self.assertEqual(set(directory.iterdir()),before)
        with db() as c:self.assertEqual(c.execute('SELECT count(*) FROM documents').fetchone()[0],0)
    def test_public_preview_blocks_write_endpoints(self):
        testapp=Flask('plans-preview');testapp.secret_key='SYNTHETIC'
        install_personal_plans(testapp,db,lambda *a:lambda f:f,lambda *a:None,now,True,lambda *a:None,Path(TMP.name)/'uploads',lambda *a:True)
        for endpoint in ['/api/personal-plans/preview','/api/personal-plans/commit']:self.assertEqual(testapp.test_client().post(endpoint,json={}).status_code,403)
if __name__=='__main__':unittest.main(verbosity=2)
