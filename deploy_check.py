"""Lokaler Vorabcheck ohne Versand. Keine Geheimnisse in Ausgaben."""
import os,sys,sqlite3,json
from pathlib import Path
from urllib.parse import urlsplit
from mail_transport import mail_ready,provider

def checks():
    result=[]
    def check(ok,label):result.append((bool(ok),label))
    check(os.environ.get('APP_PREVIEW')=='0','Echtbetrieb ohne Demo-Modus')
    key=os.environ.get('SECRET_KEY','');check(len(key)>=48 and not any(x in key.lower() for x in ['example','test-only','hier-eintragen']),'Eigener langer SECRET_KEY (mindestens 48 Zeichen)')
    u=urlsplit(os.environ.get('PUBLIC_URL',''));check(u.scheme=='https' and bool(u.hostname) and not any(x in (u.hostname or '') for x in ['localhost','example','eigene-domain']) and not u.query and not u.fragment,'Eigene HTTPS-Domain in PUBLIC_URL')
    check(os.environ.get('TRUST_PROXY')=='1','Vertrauenswürdiger Reverse Proxy konfiguriert; App-Port ausschließlich intern/Loopback')
    check(mail_ready(),'Maildienst/Absender eingerichtet und Versand bewusst freigegeben (Konfigurationscheck, kein Zustelltest)')
    check(provider()=='resend' or (provider()=='smtp' and os.environ.get('SMTP_PORT','587') in ['465','587']),'HTTPS-Maildienst oder SMTP mit TLS-Port konfiguriert')
    check(os.environ.get('LEGAL_READY')=='1','Rechtstexte nach Prüfung freigegeben')
    for name in ['LEGAL_OPERATOR','LEGAL_ADDRESS','LEGAL_CONTACT','LEGAL_PROCESSORS','LEGAL_RETENTION','LEGAL_AUTHORITY']:check(bool(os.environ.get(name,'').strip()) and '[' not in os.environ.get(name,''),name+' individuell ausgefüllt')
    p=Path(os.environ.get('DATA_DIR','data'));check((p/'hauskreis.sqlite').is_file(),'Private Datenbank vorhanden')
    if (p/'hauskreis.sqlite').is_file():
        c=sqlite3.connect(p/'hauskreis.sqlite')
        try:
            check(c.execute("SELECT count(*) FROM users WHERE role='admin' AND approved=1").fetchone()[0]>0,'Echtes Admin-Konto serverseitig angelegt')
            check(c.execute("SELECT count(*) FROM users WHERE email LIKE '%example.%' OR email LIKE 'demo%@%'").fetchone()[0]==0,'Keine Demo-/Testkonten in produktiver Datenbank')
            tables={r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            offline=c.execute('SELECT count(*) FROM offline_owners WHERE active=1').fetchone()[0] if 'offline_owners' in tables else 0
            check(c.execute("SELECT count(*) FROM owners WHERE email!=''").fetchone()[0]>0 or offline>0,'Eigentümerkontakt geprüft: tatsächliche E-Mail oder persönliche Offline-Freigabe vorhanden')
            check(c.execute("SELECT count(*) FROM owner_access WHERE active=1").fetchone()[0]>0 or offline>0,'Mindestens ein Eigentümerzugang ausdrücklich geprüft/zugelassen')
        except sqlite3.OperationalError:check(False,'Datenbankschema durch aktuellen App-/manage.py-Import migrieren')
        finally:c.close()
    for name in ['weg_general.json','maintenance_archive.json','private_documents.json']:check((p/name).is_file(),name+' im privaten Datenverzeichnis vorhanden')
    manifest=p/'private_documents.json'
    if manifest.is_file():
        import hashlib
        try:
            items=json.loads(manifest.read_text())
            con=sqlite3.connect(p/'hauskreis.sqlite');tables={r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            removed={r[0] for r in con.execute('SELECT stored FROM document_removals')} if 'document_removals' in tables else set();con.close()
            items=[d for d in items if d['stored'] not in removed];check(all((p/'uploads'/d['stored']).is_file() and hashlib.sha256((p/'uploads'/d['stored']).read_bytes()).hexdigest()==d['sha256'] for d in items),'Prüfsummen aller hinterlegten Originaldokumente stimmen')
        except Exception:check(False,'Originaldokument-Manifest lesbar und gültig')
    return result
if __name__=='__main__':
    rows=checks()
    for ok,label in rows:print(('OK    ' if ok else 'OFFEN ')+label)
    print('\nKein Penetrationstest und kein Zustelltest. HTTPS, Rollen, E-Mail-Zustellung, Dateiscans, Backups/Restore und Rechtsgrundlagen separat abnehmen.')
    sys.exit(0 if all(ok for ok,_ in rows) else 1)
