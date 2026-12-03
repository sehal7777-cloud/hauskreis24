"""Send-only provider adapters. Fixed HTTPS/TLS endpoints; never arbitrary SMTP hosts."""
import base64,json,ssl,smtplib,urllib.request,urllib.error
from email.message import EmailMessage
from email.utils import formatdate

PROVIDERS={
 'google':dict(authorize='https://accounts.google.com/o/oauth2/v2/auth',token='https://oauth2.googleapis.com/token',scope='openid email https://www.googleapis.com/auth/gmail.send'),
 'microsoft':dict(authorize='https://login.microsoftonline.com/consumers/oauth2/v2.0/authorize',token='https://login.microsoftonline.com/consumers/oauth2/v2.0/token',scope='offline_access https://graph.microsoft.com/User.Read https://graph.microsoft.com/Mail.Send')}
class ProviderError(Exception):pass
class SendUncertain(Exception):pass

def http(url,method='GET',data=None,headers=None):
    # Never follow redirects carrying authorization headers to another host.
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*args,**kwargs):return None
    req=urllib.request.Request(url,data=data,method=method,headers=headers or {})
    try:
        with urllib.request.build_opener(NoRedirect).open(req,timeout=12) as r:
            body=r.read(2*1024*1024);return json.loads(body) if body else {}
    except Exception as e:raise ProviderError('Anbieteranfrage nicht bestätigt. Berechtigung und Verbindung prüfen.') from None

def token_request(provider,payload):
    from urllib.parse import urlencode
    data=http(PROVIDERS[provider]['token'],'POST',urlencode(payload).encode(),{'Content-Type':'application/x-www-form-urlencoded'})
    if not isinstance(data.get('access_token'),str) or not data['access_token']:raise ProviderError('Kein gültiger Anbieterzugang erhalten.')
    return data

def identity(provider,token):
    headers={'Authorization':'Bearer '+token}
    if provider=='google':
        data=http('https://openidconnect.googleapis.com/v1/userinfo',headers=headers)
        if data.get('email_verified') is not True:raise ProviderError('Anbieteradresse nicht bestätigt.')
        return data.get('email','')
    data=http('https://graph.microsoft.com/v1.0/me?$select=mail,userPrincipalName',headers=headers)
    return data.get('mail') or data.get('userPrincipalName','')

def webde_check(email,password,mode='ssl465'):
    if mode not in ['ssl465','starttls587']:raise ProviderError('Unzulässiger WEB.DE-Verbindungsmodus.')
    # Socket timeouts alone do not bound DNS resolution or the whole SMTP exchange.
    # subprocess.run kills/reaps the isolated checker on timeout; no late DB save.
    import subprocess,sys
    try:
        result=subprocess.run([sys.executable,'-c','from personal_mail_transport import _webde_check_worker; _webde_check_worker()'],input=json.dumps({'email':email,'password':password,'mode':mode}).encode(),stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=18,check=False)
    except subprocess.TimeoutExpired:
        raise ProviderError('WEB.DE antwortet nicht rechtzeitig (18 Sekunden). Die Verbindung wurde nicht gespeichert. Eine gesperrte SMTP-Verbindung beim Hosting oder eine Anbieter-Störung ist möglich. Bitte die Administration um Prüfung der Hosting-/Anbieterfreigabe bitten.') from None
    except Exception:
        raise ProviderError('Der sichere WEB.DE-Verbindungstest konnte nicht gestartet werden. Administration kontaktieren.') from None
    status=result.stdout.decode('ascii',errors='ignore').strip()
    if result.returncode==0 and status=='ok':return
    if status=='auth':raise ProviderError('WEB.DE hat die Anmeldung abgelehnt. Bitte die eigene WEB.DE-Adresse und ein aktuelles App-Passwort für externe Anwendungen prüfen, nicht das normale Hauptpasswort. Nichts gespeichert.')
    if status=='tls':raise ProviderError('Die sichere TLS-Verbindung zu WEB.DE konnte nicht bestätigt werden. Nichts gespeichert. Administration kontaktieren.')
    raise ProviderError('WEB.DE ist vom Portalserver nicht sicher erreichbar oder hat den Verbindungstest abgelehnt. Den gewählten SMTP-Port 465/587 beim Hosting und die WEB.DE-Freigabe für externe Anwendungen prüfen lassen. Nichts gespeichert. Administration kontaktieren.')


def mime_message(sender,payload):
    msg=EmailMessage();msg['From']=sender;msg['To']=sender;msg['Bcc']=', '.join(x['email'] for x in payload['recipients']);msg['Subject']=payload['subject'];msg['Date']=formatdate(localtime=False);msg['Message-ID']=payload['message_id'];msg.set_content(payload['body'])
    for f in payload['attachments']:
        main,sub=f['mime'].split('/',1);msg.add_attachment(base64.b64decode(f['content']),maintype=main,subtype=sub,filename=f['name'])
    return msg

def send(provider,sender,credential,payload):
    """One confirmed submission; caller must never automatically retry ambiguous results."""
    try:
        if provider=='webde':
            msg=mime_message(sender,payload);settings=credential if isinstance(credential,dict) else {'app_password':credential,'smtp_mode':'ssl465'}
            mode=settings.get('smtp_mode','ssl465')
            if mode not in ['ssl465','starttls587']:raise ProviderError('Unzulässiger WEB.DE-Modus.')
            context=ssl.create_default_context()
            client=smtplib.SMTP_SSL('smtp.web.de',465,timeout=12,context=context) if mode=='ssl465' else smtplib.SMTP('smtp.web.de',587,timeout=12)
            with client as smtp:
                if mode=='starttls587':smtp.ehlo();smtp.starttls(context=context);smtp.ehlo()
                smtp.login(sender,settings['app_password']);refused=smtp.send_message(msg,from_addr=sender,to_addrs=[x['email'] for x in payload['recipients']])
                if refused:raise SendUncertain('Annahme für mindestens einen Empfänger unklar. Nicht automatisch erneut senden.')
        elif provider=='google':
            msg=mime_message(sender,payload)
            result=http('https://gmail.googleapis.com/gmail/v1/users/me/messages/send','POST',json.dumps({'raw':base64.urlsafe_b64encode(msg.as_bytes()).decode()}).encode(),{'Content-Type':'application/json','Authorization':'Bearer '+credential})
            if not result.get('id'):raise SendUncertain('Annahme durch Gmail nicht bestätigt.')
        else:
            message={'subject':payload['subject'],'body':{'contentType':'Text','content':payload['body']},'toRecipients':[{'emailAddress':{'address':sender}}],'bccRecipients':[{'emailAddress':{'address':x['email']}} for x in payload['recipients']],'internetMessageHeaders':[{'name':'x-hauskreis-message-id','value':payload['message_id']}],'attachments':[{'@odata.type':'#microsoft.graph.fileAttachment','name':f['name'],'contentType':f['mime'],'contentBytes':f['content']} for f in payload['attachments']]}
            http('https://graph.microsoft.com/v1.0/me/sendMail','POST',json.dumps({'message':message,'saveToSentItems':True}).encode(),{'Content-Type':'application/json','Authorization':'Bearer '+credential})
    except Exception:raise SendUncertain('Versandstatus unklar. Im eigenen Postfach prüfen; kein automatischer Neuversand.') from None


def _webde_check_worker():
    """Fixed host/ports only. Optional admin probe uses no authentication or mail."""
    import sys,socket
    try:
        data=json.loads(sys.stdin.buffer.read(4097));probe=data.get('probe') is True;mode=data.get('mode','ssl465')
        if mode not in ['ssl465','starttls587']:raise ValueError()
        if not probe and (not isinstance(data.get('email'),str) or not data['email'].lower().endswith('@web.de') or not isinstance(data.get('password'),str)):raise ValueError()
        context=ssl.create_default_context()
        client=smtplib.SMTP_SSL('smtp.web.de',465,timeout=8,context=context) if mode=='ssl465' else smtplib.SMTP('smtp.web.de',587,timeout=8)
        with client as smtp:
            if mode=='starttls587':smtp.ehlo();smtp.starttls(context=context);smtp.ehlo()
            if probe:
                code,_=smtp.ehlo()
                if code!=250:raise smtplib.SMTPException('Greeting failed')
            else:smtp.login(data['email'],data['password'])
        result='ok'
    except smtplib.SMTPAuthenticationError:result='auth'
    except socket.gaierror:result='dns'
    except ssl.SSLError:result='tls'
    except (OSError,smtplib.SMTPException):result='network'
    except Exception:result='failed'
    sys.stdout.write(result)


def webde_probe(mode='ssl465'):
    import subprocess,sys
    if mode not in ['ssl465','starttls587']:raise ProviderError('Unzulässiger WEB.DE-Modus.')
    try:
        result=subprocess.run([sys.executable,'-c','from personal_mail_transport import _webde_check_worker; _webde_check_worker()'],input=json.dumps({'probe':True,'mode':mode}).encode(),stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=18,check=False)
        status=result.stdout.decode('ascii',errors='ignore').strip() if result.returncode==0 else 'failed'
    except subprocess.TimeoutExpired:status='timeout'
    except Exception:status='failed'
    messages={'ok':'SMTP und TLS vom Portalserver erreichbar. Noch keine Anmeldung oder Versandprüfung. Jeder Eigentümer braucht die eigene WEB.DE-Freigabe und ein eigenes App-Passwort.','dns':'Der Portalserver kann smtp.web.de nicht auflösen. DNS beim Hosting prüfen lassen.','tls':'Die sichere TLS-Verbindung konnte nicht bestätigt werden. Zertifikatsprüfung nicht abschalten.','network':'SMTP/TLS vom Portalserver nicht erfolgreich erreichbar. Hosting-Portfreigabe, Verbindung und Anbieterstatus prüfen. Dies beweist allein keine bestimmte Firewall-Sperre.','timeout':'Keine Bestätigung innerhalb von 18 Sekunden. Gewählten SMTP-Port beim Hosting prüfen; gegebenenfalls den anderen sicheren Modus testen.','failed':'Erreichbarkeitstest nicht bestätigt. Administration muss die Hostingumgebung prüfen.'}
    if status not in messages:status='failed'
    return dict(status=status,message=messages[status],mode=mode,host='smtp.web.de',port=465 if mode=='ssl465' else 587)
