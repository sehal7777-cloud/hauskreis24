"""Portal mail via existing verified sender. BCC groups, no redirects/retries.
No user-supplied servers, recipients or secrets enter this adapter directly from the UI.
"""
import os,json,ssl,hashlib,base64,smtplib,time,urllib.request,urllib.error
from email.message import EmailMessage
from email.utils import formatdate
from contacts_module import email_value
from mail_transport import mail_ready,provider,_NoRedirect,MailConfigurationError


def configuration():
    sender=''
    try:sender=email_value(os.environ.get('MAIL_FROM',''))
    except ValueError:pass
    ready=mail_ready() and os.environ.get('PORTAL_MAIL_ENABLED','1')=='1'
    if provider()=='smtp':
        mode=os.environ.get('SMTP_SECURITY','ssl' if os.environ.get('SMTP_PORT')=='465' else 'starttls').lower()
        ready=ready and ((mode=='ssl' and os.environ.get('SMTP_PORT','465')=='465') or (mode=='starttls' and os.environ.get('SMTP_PORT','587')=='587'))
    return dict(ready=bool(ready),sender=sender,provider=provider(),reason='' if ready else 'Portalversand nicht bereit. Administration: vorhandenen Maildienst, MAIL_FROM und Versandfreigabe prüfen; PORTAL_MAIL_ENABLED darf nicht 0 sein.')


def fingerprint():
    return hashlib.sha256(json.dumps({k:os.environ.get(k,'') for k in ['MAIL_PROVIDER','MAIL_FROM','RESEND_API_KEY','MAIL_SEND_ENABLED','SMTP_HOST','SMTP_PORT','SMTP_USER','SMTP_PASSWORD','SMTP_SECURITY','SMTP_SEND_ENABLED','PORTAL_MAIL_ENABLED']},sort_keys=True).encode()).hexdigest()


def send(payload):
    cfg=configuration()
    if not cfg['ready']:raise MailConfigurationError('Portalversand nicht bereit.')
    sender=cfg['sender'];recipients=[email_value(x['email']) for x in payload['recipients']]
    if not 1<=len(recipients)<=100 or any(not x for x in recipients):raise MailConfigurationError('Ungültiger Empfängerkreis.')
    subject=payload['subject'];reply=email_value(payload.get('reply_to',''))
    if not subject or any(x in subject for x in '\r\n') or len(subject)>250:raise MailConfigurationError('Ungültiger Betreff.')
    accepted=rejected=unknown=0
    groups=[recipients[i:i+49] for i in range(0,len(recipients),49)]
    # 49 BCC addresses + portal To <= 50 addresses per request; at most 3 x 10s.
    for index,group in enumerate(groups):
        if index:time.sleep(0.6)  # Conservative pacing of grouped submissions; no retry.
        try:
            if cfg['provider']=='resend':
                key=os.environ['RESEND_API_KEY'].strip()
                if any(c.isspace() for c in key):raise MailConfigurationError('Maildienst-Schlüssel ungültig.')
                data=dict(from_=sender,to=[sender],bcc=[x for x in group if x.lower()!=sender.lower()],subject=subject,text=payload['body'],attachments=[dict(filename=f['name'],content=f['content'],content_type=f['mime']) for f in payload['attachments']])
                data['from']=data.pop('from_')
                if not data['bcc']:data.pop('bcc')
                if reply:data['reply_to']=reply
                ident=hashlib.sha256((payload['message_id']+':'+str(index)).encode()).hexdigest()
                req=urllib.request.Request('https://api.resend.com/emails',data=json.dumps(data).encode(),method='POST',headers={'Authorization':'Bearer '+key,'Content-Type':'application/json','Accept':'application/json','User-Agent':'Hauskreis24/1.0','Idempotency-Key':'hauskreis-portal-'+ident})
                with urllib.request.build_opener(urllib.request.HTTPSHandler(context=ssl.create_default_context()),_NoRedirect()).open(req,timeout=10) as r:
                    raw=r.read(65537)
                    if len(raw)>65536 or not 200<=r.status<300:raise ValueError()
                    result=json.loads(raw)
                    if not isinstance(result,dict) or not isinstance(result.get('id'),str) or not result['id']:raise ValueError()
                accepted+=len(group)
            else:
                msg=EmailMessage();msg['From']=sender;msg['To']=sender;msg['Subject']=subject;msg['Date']=formatdate(localtime=False)
                msg['Message-ID']='<'+hashlib.sha256((payload['message_id']+str(index)).encode()).hexdigest()+'@hauskreis24.local>'
                if reply:msg['Reply-To']=reply
                msg.set_content(payload['body'])
                for f in payload['attachments']:
                    main,sub=f['mime'].split('/',1);msg.add_attachment(base64.b64decode(f['content'],validate=True),maintype=main,subtype=sub,filename=f['name'])
                mode=os.environ.get('SMTP_SECURITY','ssl' if os.environ.get('SMTP_PORT')=='465' else 'starttls').lower();port=int(os.environ.get('SMTP_PORT','465' if mode=='ssl' else '587'));ctx=ssl.create_default_context()
                client=smtplib.SMTP_SSL(os.environ['SMTP_HOST'],port,timeout=10,context=ctx) if mode=='ssl' else smtplib.SMTP(os.environ['SMTP_HOST'],port,timeout=10)
                with client as smtp:
                    if mode=='starttls':smtp.ehlo();smtp.starttls(context=ctx);smtp.ehlo()
                    if os.environ.get('SMTP_USER'):smtp.login(os.environ['SMTP_USER'],os.environ.get('SMTP_PASSWORD',''))
                    envelope=list(dict.fromkeys(group+[sender]));refused=smtp.send_message(msg,from_addr=sender,to_addrs=envelope) or {}
                    refused_keys={x.lower() for x in refused};rejected+=sum(x.lower() in refused_keys for x in group);accepted+=sum(x.lower() not in refused_keys for x in group)
        except urllib.error.HTTPError as e:
            code=e.code;e.close()
            if 400<=code<500:rejected+=len(group)
            else:unknown+=len(group)
            # Stop instead of retrying or issuing more provider requests after failure.
            unknown+=sum(len(x) for x in groups[index+1:]);break
        except smtplib.SMTPRecipientsRefused:
            rejected+=len(group);unknown+=sum(len(x) for x in groups[index+1:]);break
        except Exception:
            unknown+=len(group)+sum(len(x) for x in groups[index+1:]);break
    status='accepted' if accepted==len(recipients) else 'rejected' if rejected==len(recipients) else 'partial' if accepted else 'unknown'
    return dict(status=status,accepted=accepted,rejected=rejected,unknown=unknown,total=len(recipients))
