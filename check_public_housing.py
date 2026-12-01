"""Temporärer Browsercheck, ausschließlich fiktive PDF; Testdatei wird wieder entfernt."""
import urllib.request,urllib.error,sqlite3,io
from pathlib import Path
from reportlab.pdfgen import canvas
from playwright.sync_api import sync_playwright
root=Path(__file__).parent;data=root/'data';file=data/'uploads'/'safe-viewer-check.pdf';pdf=canvas.Canvas(str(file));pdf.drawString(70,750,'FIKTIVER VIEWERTEST - KEINE ECHTEN WOHNUNGSDATEN');pdf.save()
c=sqlite3.connect(data/'hauskreis.sqlite');uid=c.execute('SELECT id FROM property_units WHERE unit_number=16').fetchone()[0];did=c.execute("INSERT INTO documents(name,stored,size,audience,recipients,created,user_id,unit_id,category) VALUES('Fiktiver Viewertest.pdf','safe-viewer-check.pdf',?,'unit','[]','2026-12-01T00:00:00+00:00',1,?,'report')",(file.stat().st_size,uid)).lastrowid;c.commit();c.close()
try:
 with sync_playwright() as p:
  b=p.chromium.launch(args=['--no-sandbox']);ctx=b.new_context(viewport={'width':1600,'height':1100});errors=[]
  def clean(route):
   h={k:v for k,v in route.request.headers.items() if k.lower() not in ['cookie','host','content-length']};req=urllib.request.Request(route.request.url,data=route.request.post_data_buffer,headers=h,method=route.request.method)
   try:r=urllib.request.urlopen(req,timeout=10)
   except urllib.error.HTTPError as e:r=e
   route.fulfill(status=r.status,headers={k:v for k,v in r.headers.items() if k.lower() not in ['set-cookie','transfer-encoding','content-length','content-encoding']},body=r.read())
  ctx.route('http://127.0.0.1:3000/**',clean);pg=ctx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('console',lambda m:print('CONSOLE',m.type,m.text,flush=True));pg.set_content('<iframe sandbox="allow-scripts allow-downloads" src="http://127.0.0.1:3000/" style="width:1500px;height:1000px"></iframe>');f=pg.frame_locator('iframe');f.locator('.general-hero').wait_for();f.get_by_role('button',name='Wohnungsspiegel',exact=True).click();f.locator('#housing-building-select').select_option(label='Friedrichstraße 22');f.locator('.apartment-select-item').filter(has_text='Wohnung 16').click();f.get_by_role('button',name='Dateien ansehen',exact=True).click();f.locator('[data-apartment-file]').click();
  try:f.locator('.document-canvas-pages canvas').wait_for(timeout=6000)
  except Exception:
   print('VIEWER',f.locator('#apartment-document-viewer').inner_text(),flush=True);raise
  print('Opaker iframe ohne Cookies: Wohnung 16 ausgewählt, Dateiliste und PDF-Vorschau funktionieren. Cookies:',ctx.cookies(),'JS-Fehler:',errors);assert not errors;b.close()
finally:
 c=sqlite3.connect(data/'hauskreis.sqlite');c.execute('DELETE FROM documents WHERE id=?',(did,));c.execute("DELETE FROM audit WHERE action='document_view' AND detail=?",(str(did),));c.commit();c.close();file.unlink(missing_ok=True)
