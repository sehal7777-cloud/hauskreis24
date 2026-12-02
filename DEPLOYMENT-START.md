> **Aktuelle Rollen-/Oberflächenanleitung:** `PREMIUM-PORTALE-UND-RECHNUNGEN.md`. Dieses GitHub-Quellcodepaket enthält keine privaten Originale; nachfolgende Hinweise auf Originaldateien betreffen das historische, separat private Übergabepaket.

> **Railway Hobby / HTTPS-Mail:** Die bisherigen SMTP-Hinweise gelten nur fuer SMTP-faehiges Hosting. Auf Railway Hobby `MAILVERSAND-RESEND.md` verwenden. Gmail kann Empfangspostfach bleiben, ist aber nicht der SMTP-Transport.

> **GitHub-Paket:** Dieses Repository ist flach aufgebaut (Dockerfile im Hauptverzeichnis). Private Daten sind NICHT enthalten. Für Startbefehle und die geänderten Compose-Pfade gilt zuerst `README.md`. Historische Hinweise auf ein äußeres Deployment-Verzeichnis mit `hauskreis/` beziehen sich auf das getrennte private Übergabepaket.

# Hauskreis – geschütztes Deployment vorbereiten

**Stand: 01.12.2026. Noch nicht im Internet produktiv bereitgestellt.**

Das Paket enthält echte personenbezogene Daten. Es ist **nicht verschlüsselt**. Nicht in öffentliche Repositories, Cloud-Freigabelinks oder das Webverzeichnis eines Servers laden. Auf dem eigenen Gerät und beim Transport geschützt halten.

## 1. Was jetzt enthalten ist

- 9 Gebäude und 72 quellengetreu nummerierte Wohnungen, 67 Eigentümerparteien aus der vorhandenen Versandliste.
- Echte bereinigte WEG-Gesamtzahlen 2024 und 2025, Gesamtwirtschaftspläne 2026 und 2027; echter X-/Y-Kostenvergleich.
- 107 bereinigte Reparatur-/Rücklagen-Kontobuchungen: 46 Reparaturen 2024, 13 Rücklagenbuchungen 2024, 48 Reparaturen 2025. Davon 79 mit belegbarem Gebäudebezug, 48 mit ausdrücklichem Wohnungsbezug. Ortsbezug ist kein persönlicher Kostenanteil.
- **10 Original-PDFs ausschließlich privat:** Eigentümerliste, Jahresabrechnungen 2024 und 2025, Heizkostenabrechnungen 2024 und 2025, Reparaturübersichten 2024 und 2025, Rücklagenentnahmen 2024, persönliche Wirtschaftspläne 2026 und 2027.
- Dokumentierte persönliche Jahreswerte 2024/2025 und Planwerte 2026/2027 nur für die belegte Wohnung. Die übrigen 71 Wohnungen werden nicht mit erfundenen Anteilen befüllt.
- Keine echten Handwerker-Einzelrechnungen vorhanden: Kontolisten und Jahresabrechnungen sind keine Originalrechnungen. Die neue **Belegprüfung** weist fehlende Rechnungen offen aus.
- **Keine produktiven Benutzerkonten, E-Mail-Adressen, Zugangspasswörter oder SMTP-Geheimnisse vorgegeben.** Die 67 Eigentümer-E-Mails fehlen in der ursprünglichen Liste. Tatsächliche E-Mails nach Prüfung ergänzen oder persönlich geprüfte Einmal-Einladungen für Eigentümer ohne E-Mail verwenden.

## 2. Zugangsmodell

| Rolle | Gemeinsame Zahlen und Belege | Persönliche Unterlagen | Konten / Berechtigungen |
|---|---|---|---|
| Bestätigte Eigentümerpartei | Lesen, vergleichen, Gemeinschaftsbelege hochladen, eigene Uploads löschen | Eigene zugeordnete Werte; Dateien nur mit ausdrücklicher Empfängerfreigabe | Kein Zugriff auf fremde Kontaktdatenlisten / Rollenverwaltung |
| Hausverwaltung | Ausschließlich gemeinsame PDF-Rechnungen einreichen und eigenen Belegstatus lesen. Kein Löschen, kein Chat-/Abstimmungs-/Finanzzugang | Kein Zugriff auf fremde persönliche Werte, Einzelabrechnungen oder persönliche Pläne | Keine Konten-/Stimmrechtsverwaltung |
| Eigentümer-Administration | Verwalten | Zugriff zur geprüften Zuordnung / Freigabe | E-Mails zulassen, Sitzungen/Zugänge sperren, Stimmrechte separat prüfen |

Alle echten Inhalte sind im Produktivmodus hinter dem Login. Öffentlich sind nur Anmeldeoberfläche, statische Programmdateien, Rechtstexte und ein datenfreier Healthcheck zugänglich. Die getrennte öffentliche Demo darf keine privaten Daten erhalten.

### Eigentümerkonto aktivieren

1. Administration prüft Identität und Eigentümerzuordnung **außerhalb** der App über einen bekannten, verlässlichen Kontaktweg.
2. Unter **Zugangsschutz → Prüfen / zulassen** eine persönlich bestätigte E-Mail-Adresse eintragen und die Prüfung bestätigen. Eine E-Mail im Kontaktverzeichnis allein ist noch keine Zugangsfreigabe.
3. Eigentümer öffnet **Eigentümerzugang aktivieren**, gibt die zugelassene Adresse und ein Passwort mit mindestens 14 Zeichen ein und bestätigt Portalregeln/Datenschutzhinweise.
4. Ein 8-stelliger Einmalcode wird an die geprüfte Adresse gesendet. Gültig 10 Minuten, höchstens 5 Versuche, nur im anfordernden Browser nutzbar.
5. Erst nach erfolgreichem Code entsteht das zugeordnete Eigentümerkonto. Keine Stimme wird automatisch freigegeben.
6. Jede spätere Anmeldung eines E-Mail-Kontos benötigt Passwort **und** einen neuen E-Mail-Code. Ausnahme nur für ausdrücklich persönlich freigegebene Eigentümer ohne E-Mail, siehe `ADMIN-ZUGANG-UND-DATEIRECHTE.md`. E-Mail-Codes sind kein phishing-resistentes Verfahren und schützen nicht bei kompromittiertem E-Mail-Konto; weitergehende Authentisierung ist vor risikoreicher Nutzung zu prüfen.

**Kein Zugang über Nachname/Anschrift allein.** Pro Eigentümerpartei ist derzeit eine zugelassene E-Mail vorgesehen. Gemeinsame Eigentümer, Vertretung und zusätzliche Einzelkonten bedürfen einer gesonderten Erweiterung/Prüfung; nicht ungeprüft eine Partei in mehrere Stimmen aufteilen.

### Private Altunterlagen freigeben

Die 10 Originale werden nach Anlage des ersten echten Admin-Kontos und dessen erstem App-Aufruf anhand SHA-256 geprüft registriert. Zunächst nur Administration; spätere Eigentümerkonten bekommen keinen automatischen Zugriff auf Altakten.

Unter **Dokumente → Eigentümerfreigabe prüfen** kann die Administration ein wohnungsbezogenes Dokument ausdrücklich für die aktuell zugeordnete und aktivierte Eigentümerpartei freigeben. Vorher insbesondere die Berechtigung zu Daten früherer Eigentümer/Mieter prüfen; gegebenenfalls eine geschwärzte Fassung stattdessen hochladen. Keine Pauschalfreigabe aller persönlichen Abrechnungen an alle Eigentümer.

### Sperren / Passwort vergessen

- Unter **Zugangsschutz** eine Eigentümerpartei oder ein Konto sperren. Serversitzungen werden widerrufen; eine noch vorhandene Cookie-Kopie allein funktioniert dann nicht weiter.
- Sitzungen: höchstens 8 Stunden, 30 Minuten ohne authentifizierte Aktivität.
- **Passwort vergessen**: einmaliger Reset-Link, 30 Minuten gültig, nur für berechtigte Konten. Passwortänderung widerruft bestehende Sitzungen und offene Login-Codes. Danach wieder Passwort plus neuer E-Mail-Code.
- E-Mail-Sicherheitscodes und Reset-Links nicht im Portal oder in Serverlogs ausgeben. Ausnahme: Der Admin sieht den persönlichen Offline-Aktivierungscode ausschließlich einmal bei der Ausgabe für die persönliche Übergabe, nicht später erneut. Serverzugriff ist kein regulärer Passwort-Reset für Nutzer.

## 3. Vor dem Hosting beschaffen

1. Einen selbst verwalteten Linux-Server mit Docker Engine und Compose, regelmäßig gewartet; beispielhafte Anfangsgröße 2 vCPU / 2–4 GB RAM, ausreichend Speicher und Backups. Hostingort und Auftragsverarbeitung datenschutzrechtlich prüfen.
2. Eine eigene Domain/Subdomain, DNS-Zugriff und HTTPS per vertrauenswürdigem Reverse Proxy (hier Caddy).
3. Einen SMTP-Dienst mit verifiziertem Absender. Zugangsdaten ausschließlich auf dem Server speichern. SPF, DKIM und DMARC passend zur Domain einrichten und die Zustellung tatsächlich testen.
4. Einen verantwortlichen Betreiber, fachlich geprüfte Berechtigungsregeln, vollständige Rechtstexte und einen extern geprüften Sicherheits-/Betriebsplan.

**Keine Server-/SMTP-Passwörter im Chat mitteilen.** Es wurde hier kein Hosting gebucht und keine Domain oder E-Mail eingerichtet.

## 4. Frische Installation auf dem eigenen Server

Diese Anleitung bezieht sich auf `Hauskreis-Deployment-PRIVAT.zip`. Darin liegen:

```text
hauskreis/                 aktueller Quellcode, kein Demo-Datenverzeichnis
private-data/              echte private Datenbank und Originale
compose.production.yaml    Container mit Loopback-Port und privaten Bind-Mounts
.env.production.example    leere Konfiguration, keine Geheimnisse
Caddyfile.example          Vorlage für TLS-Reverse-Proxy
DEPLOYMENT-START.md         diese Anleitung
```

**Nicht über eine bereits produktiv genutzte Datenbank kopieren.** Für Bestandsinstallationen erst Backup, Migration und Rechteprüfung durchführen. Die private Ausgangsdatenbank enthält 0 Benutzerkonten.

### 4.1 Dateien und Geheimnisse vorbereiten

Im geschützten Installationsverzeichnis auf dem Server:

```bash
cp .env.production.example .env
chmod 600 .env
openssl rand -hex 48
```

Den erzeugten Zufallswert nur in `SECRET_KEY` der `.env` eintragen. `PUBLIC_URL` auf die echte HTTPS-Adresse setzen. Alle SMTP- und `LEGAL_*`-Felder individuell ausfüllen. `APP_PREVIEW=0` lassen. `TRUST_PROXY=1` nur nutzen, wenn der App-Port wie mitgeliefert ausschließlich auf Loopback hinter genau einem vertrauenswürdigen Proxy erreichbar ist.

```bash
sudo chown -R 10001:10001 private-data
sudo chmod -R go-rwx private-data
# Verzeichnisse müssen für UID 10001 durchsuchbar bleiben:
sudo find private-data -type d -exec chmod 700 {} \;
sudo find private-data -type f -exec chmod 600 {} \;
docker compose -f compose.production.yaml build
```

Das Image läuft ohne root, ohne zusätzliche Linux-Capabilities, mit schreibgeschütztem Root-Dateisystem. Nur `/data` und temporärer Speicher sind beschreibbar. Ein Image-Build wurde in dieser Arbeitsumgebung mangels Docker-Daemon nicht ausgeführt; vor Inbetriebnahme auf dem Zielserver bauen und prüfen.

### 4.2 Echte Konten serverseitig erstellen

```bash
docker compose -f compose.production.yaml run --rm portal \
  python manage.py create-admin --email 'EURE-ECHTE-ADMIN-ADRESSE' \
  --name 'Name der verantwortlichen Person' --address 'Anschrift'

docker compose -f compose.production.yaml run --rm portal \
  python manage.py create-management --email 'ECHTE-VERWALTUNGS-ADRESSE' \
  --name 'Hausverwaltung'
```

Die Großbuchstaben-Adressen sind bewusst keine gültigen Musterkonten und müssen ersetzt werden. Passwörter werden interaktiv und verdeckt abgefragt, nicht als Kommandoargument übergeben. Auch diese Konten benötigen bei jeder Anmeldung einen E-Mail-Code. Keine Rolle lässt sich öffentlich auswählen oder durch Registrierung erhöhen.

### 4.3 HTTPS und Erstprüfung

- Caddy auf dem Host einrichten; im `Caddyfile.example` die echte Domain ersetzen und auf `127.0.0.1:3000` weiterleiten.
- Nur 80/443 öffentlich; SSH auf berechtigte Zugänge beschränken. **Port 3000 nicht öffentlich freigeben.**
- Zuerst Einrichtung nur dem Betreiber/Administrator zugänglich machen, beispielsweise über eine zusätzliche IP-Freigabe am Proxy/Firewall. Allgemeine Einladung erst nach den folgenden Prüfungen.
- SMTP konfigurieren und `SMTP_SEND_ENABLED=1` bewusst setzen. TLS wird für Sicherheits-E-Mail verwendet. Den Absender prüfen und eine tatsächliche Testanmeldung durchführen.
- `LEGAL_READY=1` erst nach fachlicher Prüfung und Vervollständigung aller Rechtstexte setzen. Eigentümeraktivierung bleibt sonst blockiert.

```bash
docker compose -f compose.production.yaml up -d portal
```

Als echter Admin anmelden → **Zugangsschutz** → erste geprüfte Eigentümer-E-Mail zulassen. Dann lokal im Container prüfen:

```bash
docker compose -f compose.production.yaml exec portal python deploy_check.py
```

Der Check versendet **keine** Testmail und ist **kein** Penetrationstest. Bei `OFFEN` nicht pauschal an alle Eigentümer freigeben. Der Check verlangt einen ersten geprüften Eigentümerzugang; daher erst den geschützten Admin-Einrichtungsweg abschließen.

Optional für bestätigte Einzel-/Sammelschreiben aus der App:

```bash
docker compose -f compose.production.yaml --profile mail up -d mail-worker
```

OTP-/Reset-E-Mails werden unmittelbar über den Sicherheits-Mailer versendet; dafür ist der Sammelmail-Worker nicht erforderlich.

## 5. Abnahme vor Freigabe an alle Eigentümer

- [ ] Anonym `/api/state`, Finanzexporte und Originaldateien abrufen: abgewiesen.
- [ ] Unbekannte E-Mail darf kein Konto aktivieren, Name/Anschrift darf keine Zugangsprüfung ersetzen.
- [ ] Einladung und Login mit tatsächlicher E-Mail-Zustellung testen, auch Spamordner/Absender.
- [ ] Falsche, verbrauchte und abgelaufene Codes prüfen; Logout und Sperre mit alter Cookie-Kopie testen.
- [ ] Ein Eigentümerkonto darf keine fremden persönlichen Dateien oder Finanzwerte abrufen.
- [ ] Verwaltung darf Gemeinschaftsbelege bearbeiten, aber keine persönlichen Abrechnungen/Pläne oder Rollenverwaltung öffnen.
- [ ] Persönliche Altakten erst nach Berechtigungsprüfung gezielt freigeben.
- [ ] Abrechnung 2024/2025 und Pläne 2026/2027 bleiben getrennt; keine Doppelzählung von Reparaturen/Rücklagen.
- [ ] Original-Handwerkerrechnung hochladen, einer Buchung zuordnen und Betragsabweichung als Prüfhinweis dokumentieren.
- [ ] Dateiscans einrichten: Dateityp-Prüfung und Zugriffsschutz sind vorhanden, **kein integrierter Malware-Scanner/Quarantäne-Workflow**. Nur berechtigte Uploads zulassen, PDFs/Office-Dateien vorab scannen. Bei hohem Risiko Quarantäne/Scanner vor Veröffentlichung ergänzen.
- [ ] Rechtsgrundlagen, Betreiberangaben, Datenschutz, Nutzungsbedingungen und AV-Verträge fachlich freigeben. Die mitgelieferten Texte sind konfigurierbare Entwürfe, keine rechtliche Sicherheitsgarantie.
- [ ] Unabhängige Sicherheitsprüfung einschließlich Authentisierung, Rechte, Dateiauslieferung und Serverkonfiguration durchführen.
- [ ] Verschlüsselte externe Backups und Wiederherstellung tatsächlich testen.

## 6. Betrieb, Sicherung und Löschung

```bash
# Sicherung im Container temporär erstellen und dann geschützt herauskopieren:
docker compose -f compose.production.yaml exec portal \
  python manage.py backup --output /tmp/hauskreis-backup.tar.gz
docker compose -f compose.production.yaml cp \
  portal:/tmp/hauskreis-backup.tar.gz ./hauskreis-backup.tar.gz
chmod 600 hauskreis-backup.tar.gz
# Backup anschließend außerhalb des Servers verschlüsselt aufbewahren.

# Täglich per Server-Timer/Cron ausführen:
docker compose -f compose.production.yaml exec -T portal python manage.py security-cleanup
```

Die Sicherung enthält Datenbank, Uploads, Dokumentmanifest, Gesamtzahlen und Maßnahmenarchiv. `SECRET_KEY`/SMTP-Zugangsdaten separat sicher verwahren; niemals in öffentlich zugängliche Sicherungen aufnehmen. Anwendung/Abhängigkeiten/Host aktuell halten. Aufbewahrungsfristen, Datenlöschungen und Umgang mit Eigentümerwechseln organisatorisch festlegen. Das Aktivitätsprotokoll ist nicht gegen Eingriffe durch Server- oder Datenbankadministration manipulationssicher.

## 7. Noch nicht erledigt

Kein Hosting/Domainkauf, kein DNS/TLS auf einem echten Zielserver, kein tatsächlicher SMTP-Zustelltest, keine Einladungen versendet, keine echten Admin-/Verwaltungs-Zugangsdaten angelegt, keine rechtliche oder unabhängige Sicherheitsabnahme. **Das Paket ist die technische Vorbereitungsgrundlage, noch keine Freigabe zum ungeprüften Live-Betrieb.**


## Alle Kostenarten im Vergleich

Neu: 37 Ist- und 34 Plan-Kennzahlen, gegliederte Kostenarten-Auswahl mit Suche und Schnellwahltasten. Alle vorhandenen Abrechnungs-/Planpositionen sind einzeln vergleichbar; Bezeichnungen werden quellentreu zugeordnet. Fehlende Positionen bleiben fehlend. Einzelwerte nur soweit dokumentiert und für das Konto freigegeben. Details: `ALLE-KOSTENARTEN.md`.


## Ergänzung: Wirtschaftsplan 2026 und Vergleich mit 2027

Der geprüfte Wirtschaftsplan 2026 ist nun zusätzlich verfügbar. Jahresauswahl für Pläne in der WEG-Gesamtübersicht, eigenständiger Plan-PDF-Export und Plan-Vergleichslinie 2026/2027. Die erneut bereitgestellte Datei 2027 ist byteidentisch und wird nicht doppelt erfasst. Details: `WIRTSCHAFTSPLAENE-2026-2027.md`.


## Aktuelle Dateirechte und Zugang ohne E-Mail

Verbindliche Bedienungsübersicht: `ADMIN-ZUGANG-UND-DATEIRECHTE.md`. Eigentümer dürfen nach ihren Rechten hochladen und nur eigene Uploads löschen. Für die Hausverwaltung gilt jetzt ausschließlich PDF-Rechnungseingang und eigener Belegstatus, ohne Löschrechte; siehe `PREMIUM-PORTALE-UND-RECHNUNGEN.md`. Nur Admin darf fremde Uploads löschen, Dateiangaben ändern und zentrale Prüfstände dokumentieren. SHA-256-Dublettenprüfung auch über Konten/Dateinamen hinweg. Persönliche Offline-Einladung für Eigentümer ohne E-Mail: 72 Stunden, fünf Versuche, einmalig; danach Passwortzugang ohne E-Mail-Zweitfaktor. Kein Offline-Sonderweg für Admin oder Verwaltung. Accounts entfernen ist kein pauschales Löschen von Nachweisen.
