"""Dauerhafter Mail-Worker. Kein Versand im Vorschaumodus, keine automatischen Wiederholungen unklarer Zustellungen."""
import os,sqlite3,smtplib,ssl,time,argparse,logging
from pathlib import Path
from datetime import datetime,timezone,timedelta
from email.message import EmailMessage
from email.utils import formatdate
from contacts_module import email_value,smtp_ready

def stamp():return datetime.now(timezone.utc).isoformat(timespec='seconds')
def deliver(item):
    sender=email_value(os.environ.get('MAIL_FROM',''))
    if not sender:raise ValueError('Absender fehlt.')
    recipient=email_value(item['email'])
    msg=EmailMessage();msg['From']=sender;msg['To']=recipient;msg['Subject']=item['subject'];msg['Date']=formatdate(localtime=False);msg['Message-ID']=item['message_id'];msg.set_content(item['body'])
    # Eine Mail pro eindeutiger Adresse. Nie andere Eigentümer in To/CC/BCC offenlegen.
    mode=os.environ.get('SMTP_SECURITY','starttls').lower();host=os.environ['SMTP_HOST'];port=int(os.environ.get('SMTP_PORT','465' if mode=='ssl' else '587'))
    context=ssl.create_default_context()
    if mode=='ssl':client=smtplib.SMTP_SSL(host,port,timeout=15,context=context)
    elif mode=='starttls':client=smtplib.SMTP(host,port,timeout=15)
    else:raise ValueError('Nur SMTP_SECURITY=starttls oder ssl erlaubt.')
    with client as smtp:
        if mode=='starttls':smtp.ehlo();smtp.starttls(context=context);smtp.ehlo()
        if os.environ.get('SMTP_USER'):smtp.login(os.environ['SMTP_USER'],os.environ.get('SMTP_PASSWORD',''))
        refused=smtp.send_message(msg,from_addr=sender,to_addrs=[recipient])
        if refused:raise smtplib.SMTPRecipientsRefused(refused)

def process_one(database,send=deliver):
    c=sqlite3.connect(database,timeout=15);c.row_factory=sqlite3.Row
    try:
        with c:
            c.execute('BEGIN IMMEDIATE')
            old=(datetime.now(timezone.utc)-timedelta(minutes=10)).isoformat(timespec='seconds')
            c.execute("UPDATE mail_items SET status='unknown',error='Worker unterbrochen; Zustellstatus manuell prüfen.',updated=? WHERE status='sending' AND updated<?",(stamp(),old))
            row=c.execute("SELECT i.*,b.subject,b.body FROM mail_items i JOIN mail_batches b ON b.id=i.batch_id WHERE i.status='queued' AND b.confirmed=1 ORDER BY i.id LIMIT 1").fetchone()
            if not row:return False
            item=dict(row);c.execute("UPDATE mail_items SET status='sending',updated=? WHERE id=?",(stamp(),item['id']))
        try:send(item);status='accepted';error=''
        except smtplib.SMTPRecipientsRefused:status='failed';error='Empfänger vom Mailserver abgelehnt.'
        except (smtplib.SMTPAuthenticationError,smtplib.SMTPConnectError,ConnectionRefusedError,ValueError):status='failed';error='SMTP-Konfiguration oder Verbindung fehlgeschlagen. Administration kontaktieren.'
        except Exception:status='unknown';error='Versandstatus unklar. Vor erneutem Versand manuell prüfen.'
        with c:
            c.execute('UPDATE mail_items SET status=?,error=?,updated=? WHERE id=?',(status,error,stamp(),item['id']))
            c.execute('INSERT INTO audit(user_id,action,detail,created) VALUES(NULL,?,?,?)',('mail_worker_result',f'Auftrag {item["batch_id"]}, Nachricht {item["id"]}: {status}',stamp()))
        logging.info('Nachricht %s: %s',item['id'],status);return True
    finally:c.close()

def main():
    p=argparse.ArgumentParser();p.add_argument('--watch',action='store_true');args=p.parse_args()
    if os.environ.get('APP_PREVIEW','0')!='0':raise SystemExit('Versand im Vorschaubetrieb gesperrt.')
    if not smtp_ready():raise SystemExit('SMTP_HOST, MAIL_FROM und SMTP_SEND_ENABLED=1 erforderlich.')
    email_value(os.environ['MAIL_FROM'])
    database=Path(os.environ.get('DATA_DIR',str(Path(__file__).parent/'data')))/'hauskreis.sqlite'
    logging.basicConfig(level=logging.INFO,format='%(asctime)s %(message)s')
    while True:
        try:worked=process_one(database)
        except sqlite3.OperationalError:worked=False;logging.warning('Datenbank noch nicht bereit.')
        if not args.watch and not worked:break
        time.sleep(2 if worked else 5)
if __name__=='__main__':main()
