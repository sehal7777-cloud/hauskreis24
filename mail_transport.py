"""Textmail per Resend-HTTPS oder TLS-SMTP. Keine Geheimnisse/Anmeldecodes in Fehlern.
Ein Empfaenger pro Aufruf; keine automatischen Wiederholungen unklarer Zustellungen.
"""
import json,os,secrets,ssl,smtplib
from email.message import EmailMessage
from email.utils import formatdate
import urllib.request
import urllib.error


class MailConfigurationError(ValueError):pass
class MailRejectedError(RuntimeError):pass
class MailUncertainError(RuntimeError):pass


def provider():return os.environ.get('MAIL_PROVIDER','smtp').strip().lower()

def mail_ready():
    from contacts_module import email_value
    if os.environ.get('APP_PREVIEW','0')!='0':return False
    try:
        if not email_value(os.environ.get('MAIL_FROM','')):return False
    except ValueError:return False
    if provider()=='resend':
        return bool(os.environ.get('RESEND_API_KEY','').strip() and os.environ.get('MAIL_SEND_ENABLED')=='1')
    if provider()=='smtp':
        return bool(os.environ.get('SMTP_HOST') and os.environ.get('SMTP_SEND_ENABLED')=='1')
    return False


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        raise MailRejectedError('Maildienst-Weiterleitung nicht erlaubt.')


def send_text(recipient,subject,text,message_id=None):
    from contacts_module import email_value
    if not mail_ready():raise MailConfigurationError('Mailversand nicht vollstaendig eingerichtet oder nicht freigegeben.')
    sender=email_value(os.environ.get('MAIL_FROM',''));recipient=email_value(recipient)
    if not recipient or not isinstance(subject,str) or not subject.strip() or len(subject)>998 or any(c in subject for c in '\r\n') or not isinstance(text,str):
        raise MailConfigurationError('Ungueltige Mailangaben.')
    if message_id is not None and (not isinstance(message_id,str) or len(message_id)>300 or any(c in message_id for c in '\r\n')):
        raise MailConfigurationError('Ungueltige Nachrichtenkennung.')
    if provider()=='resend':
        key=os.environ['RESEND_API_KEY'].strip()
        if any(c.isspace() for c in key):raise MailConfigurationError('Maildienst-Schluessel enthaelt ungueltige Zeichen.')
        payload={'from':sender,'to':[recipient],'subject':subject,'text':text}
        if message_id:payload['headers']={'Message-ID':message_id}
        # Stabil pro Worker-Auftrag, sonst je Einmalcode-Versand einmalig; keine Retry-Schleife.
        import hashlib
        ident=hashlib.sha256(message_id.encode()).hexdigest() if message_id else secrets.token_hex(24)
        req=urllib.request.Request('https://api.resend.com/emails',data=json.dumps(payload).encode(),method='POST',headers={'Authorization':'Bearer '+key,'Content-Type':'application/json','Accept':'application/json','User-Agent':'Hauskreis24/1.0','Idempotency-Key':'hauskreis-'+ident})
        opener=urllib.request.build_opener(urllib.request.HTTPSHandler(context=ssl.create_default_context()),_NoRedirect())
        try:
            with opener.open(req,timeout=15) as response:
                if not 200<=response.status<300:raise MailUncertainError('Mailannahme nicht bestaetigt; nicht automatisch erneut senden.')
                raw=response.read(65537)
                if len(raw)>65536:raise MailUncertainError('Mailannahme nicht bestaetigt.')
                data=json.loads(raw)
                if not isinstance(data,dict) or not isinstance(data.get('id'),str) or not data['id']:
                    raise MailUncertainError('Mailannahme nicht bestaetigt.')
        except urllib.error.HTTPError as e:
            code=e.code;e.close()
            if 400<=code<500:raise MailRejectedError('Maildienst hat die Anfrage abgelehnt (HTTP '+str(code)+'). Konfiguration oder Versandlimit pruefen.') from None
            raise MailUncertainError('Maildienstantwort unklar. Zustellstatus vor erneutem Versand pruefen.') from None
        except (MailRejectedError,MailUncertainError):raise
        except Exception:
            raise MailUncertainError('Maildienst nicht sicher erreichbar oder Antwort unklar. Zustellstatus vor erneutem Versand pruefen.') from None
        return
    mode=os.environ.get('SMTP_SECURITY','ssl' if os.environ.get('SMTP_PORT')=='465' else 'starttls').lower()
    if mode not in ['ssl','starttls']:raise MailConfigurationError('Nur TLS-gesicherter SMTP-Versand erlaubt.')
    try:port=int(os.environ.get('SMTP_PORT','465' if mode=='ssl' else '587'))
    except ValueError:raise MailConfigurationError('Ungueltiger SMTP-Port.') from None
    if port not in [465,587]:raise MailConfigurationError('Fuer SMTP Port 465 oder 587 verwenden.')
    if (port==465)!=(mode=='ssl'):raise MailConfigurationError('SMTP-Port und TLS-Modus passen nicht zusammen.')
    msg=EmailMessage();msg['From']=sender;msg['To']=recipient;msg['Subject']=subject;msg['Date']=formatdate(localtime=False)
    if message_id:msg['Message-ID']=message_id
    msg.set_content(text);context=ssl.create_default_context()
    if mode=='ssl':client=smtplib.SMTP_SSL(os.environ['SMTP_HOST'],port,timeout=15,context=context)
    else:client=smtplib.SMTP(os.environ['SMTP_HOST'],port,timeout=15)
    with client as smtp:
        if mode=='starttls':smtp.ehlo();smtp.starttls(context=context);smtp.ehlo()
        if os.environ.get('SMTP_USER'):smtp.login(os.environ['SMTP_USER'],os.environ.get('SMTP_PASSWORD',''))
        refused=smtp.send_message(msg,from_addr=sender,to_addrs=[recipient])
        if refused:raise smtplib.SMTPRecipientsRefused(refused)
