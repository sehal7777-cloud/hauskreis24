# Mailversand auf Railway Hobby mit Resend (HTTPS)

**Noch nicht am echten Dienst eingerichtet oder zustellgetestet.** Dieses Update ergaenzt einen HTTPS-Transport. Es erzeugt weder ein Resend-Konto noch einen API-Key und verschickt ohne deine Konfiguration keine Mail.

## Warum dieser Weg?

Railway erlaubt ausgehendes SMTP laut eigener Dokumentation erst ab Pro. Fuer Free/Trial/Hobby wird ein HTTPS-Maildienst benoetigt: https://docs.railway.com/networking/outbound-networking

Gmail kann weiterhin dein **Empfangspostfach** fuer Admin-Codes sein. Die Website verschickt ueber Resend mit einer geprueften Absenderdomain. Gmail-Passwort und Google-App-Passwort werden dafuer nicht verwendet. Eine Gmail-Verbindung in einem Chat konfiguriert nicht den Maildienst des Servers.

## 1. Resend-Konto und Absenderdomain

1. https://resend.com/ oeffnen und ein eigenes Konto erstellen. Vor Bestaetigung des Tarifs aktuelle Kosten/Limits selbst pruefen. Ein Google-Login kann fuer die Kontoanmeldung verwendet werden, falls angeboten; das ist nicht der Mailversand deiner Website.
2. Unter **Domains -> Add Domain** als vorgeschlagene eigene Absender-Subdomain `auth.hauskreis-24.de` eintragen. Das ist ein Konfigurationsvorschlag, noch kein verifizierter Absender.
3. Die von Resend konkret angezeigten DNS-Eintraege beim Domainanbieter setzen. Keine Zielwerte raten. SPF/DKIM und etwaige fuer den Versand erforderliche MX-/Return-Path-Eintraege genau nach Resend-Vorgabe uebernehmen. Bestehende Website-CNAMEs (`www`), Railway-TXT-Nachweis und vorhandene Mail-Eintraege nicht loeschen. Nicht zwei widerspruechliche SPF-TXT-Eintraege am selben Namen erstellen.
4. Auf **Verified** warten. Eine reine Sendedomain erfordert keinen Umzug deines Gmail-Postfachs und keine Aktivierung der Resend-Empfangsfunktion.
5. Open-/Click-Tracking fuer Anmeldecodes deaktiviert lassen; Region, Auftragsverarbeitung, Datenschutz und erforderliche Rechtsgrundlagen vor echtem Eigentuemerversand pruefen.

Dokumentation: https://resend.com/docs/dashboard/domains/introduction

## 2. API-Schluessel erstellen

Unter **API Keys** einen eigenen Schluessel fuer Hauskreis erstellen. Soweit angeboten auf **Sending access** und die benoetigte Domain begrenzen. Den Klartext ausschliesslich in den geheimen Railway-Variablen und ggf. einem eigenen Passwortmanager speichern.

**API-Key nie im Chat, auf GitHub, als Datei-Upload oder in Screenshots veroeffentlichen.**

## 3. Kleines Update im GitHub-Hauptverzeichnis

`Hauskreis-Resend-Update.zip` entpacken. Es enthaelt neun Quellcodedateien direkt im ZIP. Unter **Add file -> Upload files** alle neun Dateien in das bestehende Repository-Hauptverzeichnis hochladen, vorhandene gleichnamige Dateien ersetzen und committen. Nicht das ZIP selbst und keine privaten Dateien hochladen. Railway muss den neuen Commit **neu bauen**, nicht nur das alte Image neu starten.

Dateien:
- `mail_transport.py` neu: gemeinsamer HTTPS-/SMTP-Transport;
- `secure_access.py`: Aktivierung, Anmeldung und Passwort-Reset ueber den neuen Transport;
- `app.py`, `contacts_module.py`: Mailbereitschaft providerunabhaengig;
- `mail_worker.py`: bestehende Einzel-/Sammelmail-Auftraege ebenfalls ueber den neuen Transport;
- `manage.py`: zusaetzlicher manueller Testversand;
- `deploy_check.py`: passender Konfigurationscheck;
- `Dockerfile`, `container_start.py`: neuen Transport ins Image aufnehmen und Volume-Rechte beim Start richten, danach App als UID/GID 10001 starten.

Der neue Startmechanismus beginnt kurz als root zur Bereinigung der Datenrechte. Die Web-App wird **vor ihrem Import** zu UID/GID 10001 heruntergestuft; keine pauschalen Vollzugriffsrechte. Bestehende Daten werden nicht geloescht. Vor Wartung Nutzdaten angemessen sichern. Fuer eigene Compose-Umgebungen die aktualisierte vollstaendige Repository-Version und `RAILWAY-VOLUME-FIX.md` beachten.

## 4. Railway-Variablen

Im **App-Service**, nicht in der Console und nicht in der GitHub-Konfiguration, setzen:

| Name | Wert |
|---|---|
| `MAIL_PROVIDER` | `resend` |
| `RESEND_API_KEY` | Dein echter geheimer API-Key |
| `MAIL_FROM` | `zugang@auth.hauskreis-24.de` **erst nach erfolgreicher Verifizierung dieser Domain** |
| `MAIL_SEND_ENABLED` | `1` zur bewussten Versandfreigabe |
| `SMTP_SEND_ENABLED` | `0`, SMTP wird hier nicht benutzt |

Vor der Verifizierung/Einrichtung `MAIL_SEND_ENABLED=0` lassen. `APP_PREVIEW=0`, `TRUST_PROXY=1`, die korrekte `PUBLIC_URL`, deinen unveraenderten `SECRET_KEY`, das vorhandene Volume und `DATA_DIR=/data` beibehalten. `RAILWAY_RUN_UID=0` erlaubt den kurzen Entrypoint-Start; die Web-App laeuft danach mit UID 10001.

Aenderungen deployen. Nicht das Gmail-Passwort in `RESEND_API_KEY` oder `SMTP_PASSWORD` eintragen. Fuer dieses Verfahren sind SMTP_HOST/SMTP_USER/SMTP_PASSWORD nicht erforderlich.

## 5. Einmalige Zustellpruefung

Nach erfolgreichem Build und konfiguriertem, verifiziertem Absender die Server-Console oeffnen. Dort mit der **eigenen echten Empfangsadresse** statt des Platzhalters ausfuehren:

```bash
cd /app
python manage.py test-mail --to "DEINE-ECHTE-GMAIL-ADRESSE"
```

Der Test enthaelt keine Anmeldecodes, Eigentuemerdaten oder Anhaenge. Der Aufruf verschickt genau eine angeforderte Testnachricht. Posteingang und Spam pruefen. **Providerannahme ist nicht gleich Zustellung.** Bei unklarem Ergebnis vor Wiederholung den privaten Resend-Versandstatus pruefen, nicht blind mehrfach senden. Keine Provider-Antworten mit personenbezogenen Inhalten oder API-Keys veroeffentlichen.

Es gibt keinen oeffentlichen Testmail-Endpunkt. Der Befehl erfordert Zugriff auf die laufende Serverumgebung.

## 6. Erst danach Admin-Konto anlegen

```bash
python manage.py create-admin --email "DEINE-ECHTE-GMAIL-ADRESSE" --name "DEIN-NAME" --address "DEINE-ANSCHRIFT"
```

Passwort mit mindestens 14 Zeichen zweimal verdeckt eingeben. Danach auf der Website mit dieser Adresse und dem Passwort anmelden, dann den **neuen achtstelligen Code aus der E-Mail** eingeben. Kein vorgegebenenes Adminpasswort; keine Umgehung der Codepruefung. Eigentuemerkonten erst nach individueller Identitaets-/Berechtigungspruefung zulassen. Rechtstexte/Betreiberangaben muessen fuer Eigentuemerkontoaktivierung weiterhin freigegeben werden; `LEGAL_READY` nicht ungeprueft aktivieren.

## Transport/Sicherheitsgrenzen

- Festes Ziel `https://api.resend.com/emails`, verifizierte TLS-Verbindung und keine Weiterleitung mit API-Key.
- Ein Empfaenger pro Nachricht; keine fremden Eigentuemer im CC/BCC. Kein Export deines Gmail-Postfachs.
- Kein Code-/Key-/Mailinhalt in den transportseitigen Fehlermeldungen. HTTPS-Fehlerkoerper werden nicht an Nutzer weitergereicht.
- Unbekannter Provider, fehlende Freigabe oder Vorschau: kein Versand. Kein stiller Rueckfall auf SMTP.
- Keine automatischen Wiederholungen unklarer Annahmen. Sammelauftraege erhalten einen stabilen Idempotency-Key. Login-Code-Aufrufe erhalten eigene Keys.
- Anmelde- und Reset-Nachrichten werden sofort verschickt; dafuer ist **kein separater Worker** noetig. Sammel-/Einzelrundschreiben aus der bestehenden Warteschlange benoetigen weiterhin den separat gestarteten Worker (`python mail_worker.py --watch`). Keine zweite Web-App-Kopie oder mehrere gleichzeitige Volume-Writer allein fuer den Versand einrichten; den Workerbetrieb auf Railway gesondert planen.
- Versandlimits, Sperren, Spamfilter und Verfuegbarkeit des Dienstes bleiben moegliche Fehlerursachen. Ein Konfigurationscheck ist kein Mailzustelltest.

API-Dokumentation: https://resend.com/docs/api-reference/emails/send-email

## Lokaler Pruefstand

115 automatisierte Tests einschliesslich neuer HTTPS-Mocks und echtem App-OTP-Ablauf gegen simulierten Mailtransport. Synthetischer Browsercheck weiter bestanden. Keine echten Resend-Requests, API-Keys, Admin-Konten oder Testmails erzeugt. Docker-Build nicht lokal ausgefuehrt (kein Docker vorhanden); Workflow im vollstaendigen Repository vorbereitet. Tatsachlicher Railway-Build und echte Zustellung erst nach deinem Upload und der Konfiguration pruefbar.
