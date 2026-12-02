"""Synthetischer Browsercheck: Admin-OTP, Offline-Aktivierung und Upload-Rechte."""
import os,tempfile,re,shutil,json
from pathlib import Path
from urllib.parse import urlsplit
from unittest.mock import patch
TMP=tempfile.TemporaryDirectory();root=Path(__file__).parent
for src,dest in [('weg_gesamt.json','weg_general.json'),('massnahmen_gesamt.json','maintenance_archive.json')]:shutil.copyfile(root/'freigegebene_daten'/src,Path(TMP.name)/dest)
os.environ.update(APP_PREVIEW='0',SECRET_KEY='browser-test-rights-only-not-for-production-1234567890',DATA_DIR=TMP.name,PUBLIC_URL='https://private.test',LEGAL_READY='1')
from app import app,db,now
from werkzeug.security import generate_password_hash
with db() as c:
    for i,label,email in [(1,'Synthetische Partei A','member@example.test'),(2,'Synthetische Partei ohne E-Mail','')]:c.execute('INSERT INTO owners(id,label,address,house,units,verified,email) VALUES(?,?,?,?,?,0,?)',(i,label,'Testanschrift','Testgebäude',str(i),email))
    for name,email,role,oid in [('Testadmin','admin@example.test','admin',None),('Testverwaltung','management@example.test','management',None),('Testmitglied','member@example.test','member',1)]:c.execute('INSERT INTO users(name,email,address,password,role,approved,owner_id,created) VALUES(?,?,?,?,?,1,?,?)',(name,email,'Test',generate_password_hash('Testpassword1234'),role,oid,now()))
    c.execute('INSERT INTO owner_access VALUES(1,?,1,1,?)',('member@example.test',now()))
sent=[];client=app.test_client()
Path('artifacts').mkdir(exist_ok=True)
from playwright.sync_api import sync_playwright
with patch('secure_access.send_security_mail',side_effect=lambda email,subject,text:sent.append((email,text))),sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']);pg=b.new_page(viewport={'width':1440,'height':1000});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
    def handle(route):
        req=route.request;url=urlsplit(req.url);headers={k:v for k,v in req.headers.items() if k.lower() not in ['host','cookie','content-length']};r=client.open(url.path+('?' + url.query if url.query else ''),method=req.method,data=req.post_data_buffer,headers=headers,base_url='https://private.test');route.fulfill(status=r.status_code,headers={k:v for k,v in r.headers.items() if k.lower() not in ['set-cookie','content-length']},body=r.data);r.close()
    pg.route('https://private.test/**',handle)
    def login(email,password='Testpassword1234',otp=True):
        portal='management' if email.startswith('management') else 'admin' if email.startswith('admin') else 'owner'
        pg.goto('https://private.test/?portal='+portal);pg.locator('#secure-login-form').wait_for();pg.locator('#secure-login-form input[name=email]').fill(email);pg.locator('#secure-login-form input[name=password]').fill(password);pg.locator('#secure-login-form button[type=submit]').click()
        if otp:
            pg.locator('#secure-otp-form').wait_for();pg.locator('#secure-code').fill(re.search(r'\b\d{8}\b',sent[-1][1])[0]);pg.locator('#secure-otp-form button').click()
        pg.locator('.app-shell').wait_for()
    def logout():
        csrf=pg.evaluate('S.csrf');client.post('/api/logout',json={},headers={'X-CSRF-Token':csrf},base_url='https://private.test');pg.goto('https://private.test/');pg.locator('#secure-login-form').wait_for()
    login('admin@example.test');pg.get_by_role('button',name='Zugangsschutz',exact=True).click();pg.locator('[data-offline-invite="2"]').click();pg.locator('#access-offline-invite-form input[name=identity_checked]').check();pg.locator('#access-offline-invite-form button').last.click();pg.get_by_text('Nur jetzt sichtbar · persönlich übergeben',exact=True).wait_for();codes=pg.locator('.modal code').all_text_contents();assert len(codes)==3;pg.locator('[data-act=close]').last.click();logout()
    pg.get_by_role('button',name='Einmalcode ohne E-Mail einlösen',exact=True).click();f=pg.locator('#secure-offline-form')
    for name,value in zip(['login_name','invitation','code'],codes):f.locator(f'[name={name}]').fill(value)
    f.locator('[name=password]').fill('My-offline-password-123!');f.locator('[name=terms]').check();f.locator('button').last.click();pg.locator('#secure-login-form').wait_for();login(codes[0],'My-offline-password-123!',False)
    assert not pg.get_by_role('button',name='Zugangsschutz',exact=True).count();pg.get_by_role('button',name='Dokumente',exact=True).click();pg.get_by_role('button',name='Datei hochladen',exact=False).click();pg.locator('#upload-form input[name=file]').set_input_files({'name':'Gemeinschaft-Test.pdf','mimeType':'application/pdf','buffer':b'%PDF-1.4\nsynthetic-shared'});pg.locator('#upload-form input[name=privacy_checked]').check();pg.locator('#upload-form button').last.click();pg.locator('.premium-document-row').filter(has_text='Gemeinschaft-Test.pdf').wait_for();assert pg.locator('[data-doc-delete]').count()==1;assert pg.locator('[data-doc-edit]').count()==1;pg.get_by_role('heading',name='PDF-Zahlen prüfen und bestätigen',exact=True).wait_for();pg.get_by_role('button',name='Fenster schließen',exact=True).click()
    pg.get_by_role('button',name='Datei hochladen',exact=False).click();pg.locator('#upload-form input[name=file]').set_input_files({'name':'Anderer-Name.pdf','mimeType':'application/pdf','buffer':b'%PDF-1.4\nsynthetic-shared'});pg.locator('#upload-form input[name=privacy_checked]').check();pg.locator('#upload-form button').last.click();pg.get_by_text('Diese Datei ist bereits hinterlegt.',exact=False).wait_for();assert pg.locator('#upload-form').count()==1;pg.get_by_role('button',name='Schließen',exact=True).click();logout()
    login('management@example.test');pg.locator('.manager-shell').wait_for();assert not pg.locator('.invoice-card').count();assert not pg.locator('[data-doc-delete],[data-doc-edit],[data-page=discussions],[data-page=evidence]').count();assert client.get('/api/evidence',base_url='https://private.test').status_code==403;logout()
    login('admin@example.test');pg.get_by_role('button',name='Dokumente',exact=True).click();pg.locator('[data-doc-edit]').first.click();pg.locator('#access-document-edit-form [name=name]').fill('Korrigierter-Beleg.pdf');pg.locator('#access-document-edit-form button').last.click();pg.get_by_text('Korrigierter-Beleg.pdf',exact=True).wait_for();pg.on('dialog',lambda d:d.accept());pg.locator('[data-doc-delete]').first.click();pg.locator('.premium-document-row').wait_for(state='detached');pg.get_by_role('button',name='Zugangsschutz',exact=True).click();pg.locator('[data-access-owner]').first.wait_for();pg.locator('#toasts').evaluate('e=>e.replaceChildren()');pg.screenshot(path='artifacts/hauskreis-24-admin-zugangsverwaltung.png',full_page=True)
    pg.set_viewport_size({'width':390,'height':844});assert not pg.evaluate('document.documentElement.scrollWidth>innerWidth');assert not errors,errors;b.close()
print('Browser bestanden: Admin-E-Mail-OTP, persönlicher Offline-Code, eigenes Passwort, Upload für alle, Dublettensperre, fremde Dateien unveränderbar, Admin-Korrektur und Löschung, Mobilansicht. Nur synthetische Konten/kein Versand.')
