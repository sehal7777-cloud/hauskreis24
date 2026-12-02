"""Synthetischer Browsercheck: Kontakte ergaenzen ohne Kontoanlage oder Versand."""
import csv,io
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
from test_pdf_import import ImportTests,db
ImportTests.setUpClass();fixture=ImportTests();fixture.setUp();client=fixture.c
with db() as c:c.execute("UPDATE owners SET units='254/001',source_key='synthetic:001' WHERE id=1")
text=io.StringIO();w=csv.DictWriter(text,fieldnames=['label','house','units','source_key','email'],delimiter=';');w.writeheader();w.writerow({'label':'Test','house':'Test','units':'254/001','source_key':'synthetic:001','email':'contact@example.test'})
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']);pg=b.new_page(viewport={'width':1440,'height':1000});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
    def handle(route):
        req=route.request;url=urlsplit(req.url);headers={k:v for k,v in req.headers.items() if k.lower() not in ['host','cookie','content-length']}
        r=client.open(url.path+('?' + url.query if url.query else ''),method=req.method,data=req.post_data_buffer,headers=headers,base_url='https://localhost')
        route.fulfill(status=r.status_code,headers={k:v for k,v in r.headers.items() if k.lower() not in ['set-cookie','content-length']},body=r.data);r.close()
    pg.route('https://localhost/**',handle);pg.goto('https://localhost/');pg.locator('.app-shell').wait_for();pg.locator('[data-page=members]').first.click();pg.locator('[data-email-contacts]').click()
    pg.locator('#contact-emails-preview input[name=file]').set_input_files({'name':'synthetic.csv','mimeType':'text/csv','buffer':text.getvalue().encode()});pg.locator('#contact-emails-preview button[type=submit]').click();pg.locator('#contact-emails-commit').wait_for()
    with db() as c:assert c.execute('SELECT email FROM owners WHERE id=1').fetchone()[0]==''
    pg.locator('#contact-emails-commit [name=confirm]').check();pg.locator('#contact-emails-commit button[type=submit]').click();pg.locator('#contact-emails-commit').wait_for(state='detached');pg.get_by_text('1 Kontaktadressen ergänzt.',exact=False).wait_for()
    with db() as c:
        assert c.execute('SELECT email FROM owners WHERE id=1').fetchone()[0]=='contact@example.test'
        assert c.execute('SELECT count(*) FROM owner_access').fetchone()[0]==0
        assert c.execute('SELECT count(*) FROM users').fetchone()[0]==3
        assert c.execute('SELECT count(*) FROM mail_batches').fetchone()[0]==0
    assert not errors,errors;b.close()
print('Kontakt-Browsercheck bestanden: private CSV, Zuordnungsvorschau, ausdrueckliche Bestaetigung, nur Kontaktadresse gespeichert; keine neuen Konten/Freigaben/Mails. Ausschliesslich synthetische Daten.')
