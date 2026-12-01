"""Administration nur auf dem Server ausführen, niemals als öffentliche Route."""
import argparse, getpass, os, sqlite3, tarfile, tempfile, json
from datetime import datetime, timezone
from pathlib import Path
from app import app, db, DATA, UPLOAD, PREVIEW, now
from werkzeug.security import generate_password_hash

parser=argparse.ArgumentParser(description='Hauskreis Serververwaltung')
sub=parser.add_subparsers(dest='command',required=True)
a=sub.add_parser('create-admin');a.add_argument('--email',required=True);a.add_argument('--name',required=True);a.add_argument('--address',required=True)
m=sub.add_parser('create-management');m.add_argument('--email',required=True);m.add_argument('--name',required=True);m.add_argument('--address',default='Hausverwaltung')
t=sub.add_parser('test-mail');t.add_argument('--to',required=True)
b=sub.add_parser('backup');b.add_argument('--output',required=True)
sub.add_parser('security-cleanup')
args=parser.parse_args()
if args.command in ['create-admin','create-management']:
    if PREVIEW: raise SystemExit('Admin für den Echtbetrieb bitte mit APP_PREVIEW=0 und eigener DATA_DIR anlegen.')
    password=getpass.getpass('Neues Passwort (mindestens 14 Zeichen): ')
    if not 14<=len(password)<=256 or password!=getpass.getpass('Passwort wiederholen: '): raise SystemExit('Passwörter stimmen nicht überein oder Länge ungültig.')
    with db() as c:
        if c.execute('SELECT id FROM users WHERE email=?',(args.email.lower(),)).fetchone(): raise SystemExit('Adresse bereits vergeben. Keine automatische Rechteerhöhung.')
        from contacts_module import email_value
        email=email_value(args.email).lower()
        if not email:raise SystemExit('E-Mail fehlt.')
        role='admin' if args.command=='create-admin' else 'management'
        c.execute("INSERT INTO users(name,email,address,password,role,approved,created) VALUES(?,?,?,?,?,1,?)",(args.name,email,args.address,generate_password_hash(password),role,now()))
    print(role+'-Konto angelegt. E-Mail-OTP für jede produktive Anmeldung erforderlich.  Noch kein Stimmrecht: nach Anmeldung eine geprüfte Einheit zuordnen.')
elif args.command=='test-mail':
    if PREVIEW:raise SystemExit('Testversand im Vorschaumodus gesperrt.')
    from mail_transport import send_text
    try:
        send_text(args.to,'Hauskreis 24 · Versandtest','Dies ist die von der Administration angeforderte Testnachricht. Sie enthaelt keinen Anmeldecode und keine Eigentuemerdaten. Wenn Sie diesen Test nicht angefordert haben, informieren Sie die Portal-Administration.')
    except Exception:
        raise SystemExit('Versand nicht bestaetigt. Konfiguration und privaten Maildienst-Status pruefen; keine API-Schluessel oder Anmeldecodes veroeffentlichen.')
    print('Maildienst hat die Testnachricht angenommen. Jetzt Posteingang und Spam pruefen; Annahme ist noch kein Zustellnachweis.')
elif args.command=='backup':
    output=Path(args.output).resolve()
    if output==DATA or DATA in output.parents: raise SystemExit('Sicherung außerhalb von DATA_DIR ablegen.')
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        target=Path(tmp)/'hauskreis.sqlite'
        source=sqlite3.connect(DATA/'hauskreis.sqlite'); dest=sqlite3.connect(target)
        source.backup(dest); dest.close(); source.close()
        with tarfile.open(output,'w:gz') as archive:
            archive.add(target,arcname='hauskreis.sqlite')
            archive.add(UPLOAD,arcname='uploads')
            for name in ['private_documents.json','weg_general.json','maintenance_archive.json']:
                if (DATA/name).is_file():archive.add(DATA/name,arcname=name)
    output.chmod(0o600)
    print('Sicherung erstellt:',output)
    print('Enthält vertrauliche Daten. Extern verschlüsseln und Wiederherstellung testen. SECRET_KEY separat sicher verwahren.')

elif args.command=='security-cleanup':
    import time
    with db() as c:
        t=time.time()
        c.execute('DELETE FROM offline_invites WHERE expires<?',(t-86400,))
        c.execute('DELETE FROM access_otps WHERE expires<?',(t-86400,))
        c.execute('DELETE FROM access_sessions WHERE expires<? OR last_seen<?',(t,t-1800))
        c.execute('DELETE FROM access_limits WHERE until<?',(t,))
        c.execute('DELETE FROM limits WHERE until_ts<?',(t,))
    print('Abgelaufene Sicherheitsdatensätze bereinigt; keine Dokumente oder Finanzwerte gelöscht.')
