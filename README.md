# Aktuell: Jahre 2022 bis 2027

[Abrechnungen 2022–2025 und Wirtschaftspläne 2026–2027](ABRECHNUNGEN-2022-BIS-2027.md), Programmstand `archive-2022-2027-1`. Die beiden zusätzlichen Gesamtspalten sind enthalten, ohne persönliche Anteile oder Originaldateien.

# Aktuell: Rechnungen und Ladezeiten

[Weitere Gesamtabrechnungen hochladen und vergleichen – Ladefix](RECHNUNGEN-UPLOAD-UND-LADEZEIT.md), Programmstand `upload-performance-1`. Enthält weiterhin die zentrale Admin-Anbieter-Einrichtung und sämtliche bestehenden Mailrechte.

# Aktuelle E-Mail-Einrichtung

[Anbieter zentral als Admin einrichten – Google, Outlook und WEB.DE](MAIL-ANBIETER-ZENTRAL-EINRICHTEN.md). Zentraler Hauskreis-Versand ausschließlich für Admins; Eigentümer nutzen private Postfächer.

## Aktuelle Mailrechte: zentraler Portalversand nur Admin

Die frühere Freigabe für alle Eigentümer wurde ausdrücklich zurückgenommen. Seit `admin-portal-google-1` darf nur die Administration über die zentrale Portaladresse senden – auch ältere offene Eigentümer-Vorschauen sind gesperrt. Eigentümer behalten das gemeinsame Adressbuch und senden nur mit einem eigenen verbundenen Postfach. Fehlende Google-/Microsoft-Einrichtung wird neben den deaktivierten Knöpfen erklärt. [Aktuelle Rechte, Google-Einrichtung und Update](ADMIN-PORTALMAIL-UND-GOOGLE.md). Keine Live-Einrichtung oder Bereitstellung durch diese Lieferung.

## WEB.DE-Verbindungsdialog: feste Wartezeit und klare Rückmeldung

Programmstand `webde-timeout-1`: isolierter Verbindungstest mit 18 Sekunden Gesamtfrist und Browser-Wartegrenze von 28 Sekunden, dauerhafte Fehlermeldung, Statusabfrage und direkter Wechsel zum Portalversand. Keine Garantie gegen Hosting-/Anbietersperren. [Korrektur und Installation](WEBDE-VERBINDUNG-ZEITLIMIT.md). Noch nicht durch diese Lieferung live installiert.

## E-Mail für alle ohne privates Postfach

Alle freigeschalteten Eigentümer können über den vorhandenen bereiten Portal-Maildienst senden: veröffentlichte Kontakte wählen, Vorschau prüfen, ausdrücklich bestätigen. BCC, nachvollziehbare Eigentümerkennzeichnung, eigene Antwortadresse und offen erklärte Kopie an die Portaladresse; Versandlimits und kein automatischer Neuversand. Private Verbindungen bleiben optional. [Anleitung, Voraussetzungen und Not-Aus](PORTALVERSAND-FUER-ALLE.md). Version `owner-portal-mail-1`, kein bereits erfolgtes Live-Deployment.

## Admin: Abstimmungen löschen

Nur Admins können beliebige Abstimmungen mit Löschgrund und Bestätigung aus der normalen Ansicht entfernen. Frage und Stimmen bleiben im geschützten Adminarchiv erhalten; keine rechtliche Beschlussaufhebung. [Bedienung und Update](ADMIN-ABSTIMMUNGEN-LOESCHEN.md). Programmstand `admin-poll-delete-1`.

## Aktuelle Menüanordnung der Informationen

**Informationen** steht unten im Hauptmenü nach **Eigentümer** (beim Admin vor Zugangsschutz), nicht unter Belegprüfung. Dort werden Einträge hinzugefügt oder berechtigt gelöscht. Nur die Übersicht/Kostenstartseite zeigt das vordere Infofeld: ausschließlich veröffentlichter Text und freiwilliges Termindatum, ohne Überschrift, Erklärung, Verfasser oder Knöpfe. Auf Belegprüfung und anderen Arbeitsseiten kein Infofeld. [Aktuelle Austausch-Anleitung](INFOFELD-MENUE.md).

## Aktuell: gemeinsame Eigentümer-Inhaltsrechte und Infofeld

Alle freigeschalteten Eigentümer können Kosten, Zahlungen, Abrechnungen, Maßnahmen und sonstige Dateien aller Wohnungen gemeinsam ansehen und fachliche Inhalte bearbeiten. **Eigene persönliche Wirtschaftspläne bleiben geschützt.** Dateien löschen nur Hochladender oder Admin; Zugangsschutz und technische Verwaltung bleiben Adminsache. Breites Infofeld unter der Kopfzeile: Eigentümer schreiben, Eigentümer und Hausverwaltung lesen, Verfasser/Admin löschen. [Aktuelle Anleitung und Rechteübersicht](EIGENTUEMER-INHALTE-UND-INFOFELD.md). Diese ausdrückliche neue Freigabe ersetzt die engeren Sichtbarkeitsangaben in früheren Versionsanleitungen.

## Einfache Abstimmungen durch alle Eigentümer

Freigeschaltete Eigentümer können neue unverbindliche Meinungsbilder starten: Frage, freiwillige Beschreibung, Enddatum. Alle beim Start freigeschalteten Eigentümerparteien mit aktivem berechtigtem Konto können unabhängig von formellen Stimmrechten antworten; eine Antwort je Partei. Formelle Verfahren und bestehende Abstimmungen behalten ihre gesonderten Regeln. [Anleitung](EINFACHE-ABSTIMMUNGEN.md).

## Eigentümer: alle Straßen, Gebäude und Wohnungen sichtbar

Freigeschaltete Eigentümer sehen die vollständige Gebäude-/Wohnungsstruktur wie die Administration – auch ohne eigene Wohnungszuordnung. Fremde persönliche Dateien, Kontowerte, Zuordnungen und private Vorgänge bleiben serverseitig geschützt. [Update-Anleitung](EIGENTUEMER-ALLE-GEBAEUDE.md).

# hauskreis-24

Deutschsprachiges Eigentümerportal mit geschütztem Zugang, Dokumentenverwaltung und quellenbasiertem Kostenvergleich.

**GitHub-fertiger Quellcode · Stand 01.12.2026 · noch nicht produktiv im Internet bereitgestellt.**

> **Keine privaten Dateien auf GitHub hochladen.** Dieses Paket enthält keine Eigentümerliste, persönlichen Originale, Datenbanken, produktiven Konten oder Zugangsschlüssel. Bereinigte, ausdrücklich freigegebene WEG-Gesamtdaten und die Haus-/Wohnungsstruktur sind enthalten. Ein **privates Repository** wird trotzdem empfohlen. Die vertraulichen `Hauskreis-…-PRIVAT.zip`-Pakete gehören weder ins Repository noch in Releases oder Issues.

## Neu: eigener Wirtschaftsplan je Wohnung und Jahr

Eigentümer laden ihre eigene PDF mit ausdrücklich gewähltem Planjahr hoch. Gleiche Wohnung und gleiches Jahr: bestehende Fassung erst nach Vorschau und zusätzlicher Bestätigung ersetzen; andere Jahrgänge behalten. Ersetzte Dateien bleiben geschützt im Fassungsarchiv. Ohne eigenen Plan ist die persönliche Anzeige vorläufig; Upload und geprüfte Zahlenübernahme bleiben getrennt. **[Anleitung ohne Terminal](EIGENER-WIRTSCHAFTSPLAN-JE-JAHR.md)**. Kein Live-Upload oder Deployment durch diese Lieferung.

## Neu: CSV hochladen und passende Eigentümer gemeinsam freigeben

Unter Zugangsschutz gibt es einen direkten CSV-Upload. Automatisch vorhandene Parteien zuordnen, E-Mail-Adressen übernehmen, eine gemeinsame Vorschau prüfen und alle passenden Zugänge mit einem Klick freigeben. Passende bestehende Konten werden aktiviert, keine neuen Konten oder Stimmrechte erzeugt. Unklare Fälle bleiben mit Grund zur Einzelprüfung; normale Anmeldung mit E-Mail-Code bleibt erhalten. **[Anleitung ohne Terminal](CSV-SAMMELFREIGABE.md)**. Private CSV nicht ins Repository laden.

## Korrektur: alles in einer Kopfzeile und offenes Eigentümer-Adressbuch

Menü, Titel und Symbole bei allen geprüften Bildschirmbreiten in einer einzigen Kopfzeile statt zweireihig. Nur eine Mülltonne mit dem nächsten amtlichen Termin, größerer einzelner Rechner oben mit × und ohne automatisches Öffnen der Gerätetastatur beim Antippen der Rechentasten. Austausch über dasselbe Symbol, ×, freie Kopfleiste oder Escape schließen und zur vorherigen Ansicht zurückkehren. Grüne Zahl zeigt ungelesene fremde Chatbeiträge, pro Konto gespeichert. Das Adressbuch ist für alle freigeschalteten Eigentümer offen, ohne zusätzlichen Freigabeschalter. **[Austausch-Anleitung](KOPFLEISTE-UND-AUSTAUSCH-KORREKTUR.md)**.

## Neu: Startlogo und persönliche Postfächer

Eigenes Startlogo, gemeinsames geprüftes Eigentümer-Adressbuch, Empfängerauswahl und Versand mit Anhängen aus dem jeweils eigenen Gmail-/Hotmail-/WEB.DE-Postfach. Unter Zugangsschutz verwaltbar, keine Kontenerzeugung aus Kontaktadressen. Gmail/Microsoft benötigen eine einmalige Anbieter-App-Registrierung; WEB.DE ein persönliches App-Passwort. **[Installation und Einrichtung ohne Terminal](STARTLOGO-UND-EIGENES-POSTFACH.md)**. Private Import-CSV niemals ins Repository laden. Anbieterflüsse synthetisch geprüft, kein Live-Versandtest und noch kein Deployment dieser Version.

## Neu: Premium-Feinschliff mit Sprachnachrichten und Abfallkalender

Kompakter Themenchat mit echter Aufnahme/Vorschau/Versand, Emojis, funktionierende Dokumentensuche mit Filtern, fünf Wohnungsbereiche als Boxen, geschützte Diagrammbeschriftungen, linker Menüzug, lokaler Dropdown-Rechner und je Hausadresse geprüfter amtlicher Abfallkalender für Dezember 2026/2027. Sammelfreigabe nur bestehender eindeutig geprüfter Eigentümerkonten im Adminbereich. Eigentümerstammdaten bearbeitbar und aus aktivem Verzeichnis entfernbar, historische Referenzen bleiben geschützt erhalten. **Anleitung: [PREMIUM-FEINSCHLIFF-UPDATE.md](PREMIUM-FEINSCHLIFF-UPDATE.md)**. Keine automatische Live-Freischaltung; Konten, Datenbank und Volume bleiben erhalten.

## Hausverwaltung ohne Terminal einrichten

Nach dem Dateiaustausch als Administration **Zugangsschutz → Hausverwaltung hinzufügen** öffnen. Geprüfte Adresse für sieben Tage freigeben; die Verwaltung setzt ihr eigenes Passwort und bestätigt ihr Postfach per E-Mail-Code. Bestehende Konten werden niemals überschrieben. Anleitung: **[EINFACH-ERSETZEN-VERWALTUNGSZUGANG.md](EINFACH-ERSETZEN-VERWALTUNGSZUGANG.md)**. Keine echten Anmeldeadressen oder Passwörter im Quellcode.

## Neues Premium-Update

Themenchat mit Papierflieger-Sendetaste, drei einheitliche Anmeldeeingänge und ein serverseitig auf PDF-Rechnungen beschränktes Hausverwaltungsportal. Unter **Dokumente → Rechnungsprüfung** werden Belege manuell Jahreskostenpositionen zugeordnet, ohne Kosten doppelt zu buchen. Maßgebliche Anleitung: **[PREMIUM-PORTALE-UND-RECHNUNGEN.md](PREMIUM-PORTALE-UND-RECHNUNGEN.md)**. Keine Live-Bereitstellung durch dieses Paket.

## Funktionen

- Adminzugang mit Passwort + E-Mail-Einmalcode; geprüfte Eigentümerfreigabe statt offener Namensregistrierung.
- Persönlich übergebene Einmal-Aktivierung für Eigentümer ohne E-Mail: 72 Stunden, fünf Versuche, einmalig. Danach bewusster Passwort-Sonderzugang ohne E-Mail-Zweitfaktor. Kein solcher Sonderweg für Admin/Verwaltung.
- Eigentümer dürfen eigene Unterlagen nach ihren Freigaben hochladen und löschen. Hausverwaltung ausschließlich PDF-Rechnungseingang und eigener Einreichungsstatus, keine Löschung oder anderen Bereiche. Nur Admin darf fremde Uploads löschen oder Dokumentangaben ändern.
- SHA-256-Dublettenprüfung über Dateinamen/Konten hinweg, auch bei parallelen Uploads.
- Persönliche Wohnungsunterlagen separat geschützt, keine pauschale Freigabe an die Gemeinschaft.
- 9 Gebäude / 72 Wohnungen als Struktur, getrennt von Eigentümerzuordnungen und Stimmrechten.
- Abrechnungen 2024/2025 und Pläne 2026/2027 getrennt; 37 Ist-/34 Planoptionen, echte X-/Y-Grafiken, CSV/SVG/PDF-Exporte.
- Fehlende Beträge bleiben fehlend, nicht null; keine erfundene Verteilung auf Gebäude/Wohnungen.
- Belegprüfung und gemeinsame Prüfvermerke nur administrativ bearbeitbar.

Die getrennten Diskussions-/Abstimmungsfunktionen ersetzen keine rechtliche Prüfung. Mehrere Wohnungen erzeugen nicht automatisch mehrere Stimmen.

## 1. Auf GitHub hochladen

Siehe **[GITHUB-START.md](GITHUB-START.md)**. Wichtig: **den Inhalt dieses Quellcodeordners** hochladen, nicht das ZIP als einzelne Datei und nicht das private Installationspaket.

Das Projekt liegt direkt im Repository-Hauptverzeichnis: `app.py`, `Dockerfile`, `requirements.txt` und `.github/` müssen dort sichtbar sein.

**GitHub Pages reicht nicht aus:** Flask, SQLite, Anmeldung und Uploads benötigen einen laufenden Server. Dieses Repository ist die Quellcodeverwaltung, kein automatisch eingeschalteter Webdienst.

## 2. Lokale Testvorschau ohne Docker

Voraussetzungen: Python 3.12 oder 3.13. Die folgenden Terminalbefehle sind für Linux/macOS bzw. eine Bash-Shell gedacht.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
APP_PREVIEW=1 DATA_DIR=./preview-data gunicorn --bind 127.0.0.1:3000 --workers 1 --no-control-socket app:app
```

Im Browser `http://127.0.0.1:3000` öffnen und **Testvorschau als Admin öffnen** wählen. Nur lokal verwenden und keine personenbezogenen Unterlagen hochladen. Vorschaukonten sind keine produktiven Zugänge.

Optional vor dem ersten Start die bereinigten Vergleichsquellen bereitstellen:

```bash
mkdir -p preview-data
cp freigegebene_daten/weg_gesamt.json preview-data/weg_general.json
cp freigegebene_daten/massnahmen_gesamt.json preview-data/maintenance_archive.json
```

Ohne diesen Schritt bleibt die Gesamtdatenansicht leer; es werden keine persönlichen Werte ergänzt. Die Vorschau verwendet synthetische Konten, kann daneben die ausdrücklich bereinigten Gemeinschaftszahlen zeigen und bleibt vom späteren Produktivdatenbestand getrennt.

## 3. Lokale Vorschau mit Docker

```bash
docker compose -f compose.preview.yaml up --build
```

Danach `http://127.0.0.1:3000`. Der separate Vorschau-Datenbereich ist ein Docker-Volume. Die Docker-Vorschau kopiert keine privaten Daten und übernimmt die optionalen lokalen Dateien aus `preview-data/` nicht automatisch. Im Image ist die anonymisierte Hausstruktur enthalten, nicht automatisch die WEG-Gesamtauswertung.

## 4. Tests und automatische GitHub-Prüfungen

```bash
python -m pip install -r requirements-test.txt
python scripts/check_repository.py
python scripts/run_tests.py
```

**Nicht `unittest discover` verwenden:** Die Suiten initialisieren unterschiedliche temporäre App-Konfigurationen und laufen absichtlich in getrennten Prozessen. Der Runner startet alle zehn Suiten; aktuell insgesamt **115 Tests**.

Optionaler synthetischer Browsercheck:

```bash
python -m playwright install --with-deps chromium
python check_upload_access.py
```

Dieser Test prüft Admin-E-Mail-OTP mit simuliertem Mailtransport, persönliche Offline-Aktivierung, Upload, Dublettensperre und Fremddateischutz. Keine echten Konten und kein echter E-Mail-Versand. Browserartefakte liegen in `artifacts/`, das nicht versioniert wird.

Unter **Actions** läuft bei Push auf `main`, Pull Requests oder manuellem Start:

- Repository-Schutzprüfung und Python-/JavaScript-Syntax;
- alle Tests mit Python 3.12 und 3.13;
- synthetischer Chromium-Browsercheck unter Python 3.13;
- Docker-Build ohne private Dateien.

Die Workflow-Datei benötigt keine produktiven Secrets und führt **keine Bereitstellung** durch. Die tatsächlichen GitHub-Actions-Ergebnisse entstehen erst nach dem Upload; der Docker-Build wurde in der ursprünglichen Arbeitsumgebung mangels Docker nicht lokal ausgeführt.

## Railway-Volume: `/data/uploads` ohne Schreibrechte

Bei `PermissionError: /data/uploads` siehe **[RAILWAY-VOLUME-FIX.md](RAILWAY-VOLUME-FIX.md)**. Der Docker-Entrypoint richtet nun beim Containerstart die Rechte im Daten-Volume ein und wechselt vor dem App-Import zu UID/GID 10001. `RAILWAY_RUN_UID=0` ermoeglicht nur diesen kurzen Startschritt; die Web-App laeuft danach eingeschraenkt. Volume/Schluessel nicht loeschen, kein `chmod 777`.

## 5. Geschützter Echtbetrieb

**Nur nach Einrichtung/Abnahme von Hosting, HTTPS, SMTP, Datenschutz und Backups.**

1. Auf dem Server das Repository klonen.
2. `.env.production.example` nach `.env` kopieren. `SECRET_KEY` mit einem eigenen zufälligen Wert setzen, z. B. lokal mit `openssl rand -hex 48`. Domain, SMTP und Betreiberangaben tatsächlich ausfüllen. Keine echten Werte committen oder im Chat posten.
3. Den geschützten Ordner `private-data/` außerhalb der Git-Historie bereitstellen. Das separate private Datenpaket wird nur auf dem Server dort eingespielt, nicht auf GitHub. Kein produktiver Datenbestand in diesem Repository.
4. Bei Linux-Bind-Mounts muss der Datenordner für den Containerbenutzer UID **10001** les-/schreibbar sein. Der neue Entrypoint korrigiert die Eigentümerschaft beim Start. Niemals pauschal `chmod 777` verwenden. Bei eigener Capabilities-Konfiguration die Hinweise in `RAILWAY-VOLUME-FIX.md` beachten.
5. `docker compose -f compose.production.yaml build` und danach `docker compose -f compose.production.yaml up -d portal` ausführen. Port 3000 ist ausschließlich an Server-Loopback gebunden.
6. Caddy auf dem Host mit eigener Domain und der Vorlage `Caddyfile.example` als HTTPS-Proxy konfigurieren. DNS, TLS, Firewall und `TRUST_PROXY=1` prüfen.
7. Erstes Admin-Konto einmalig serverseitig anlegen, mit **deinen echten Angaben**:

```bash
docker compose -f compose.production.yaml exec portal \
  python manage.py create-admin \
  --email 'DEINE-TATSAECHLICHE-ADMIN-EMAIL' \
  --name 'DEIN-NAME' --address 'DEINE-ANSCHRIFT'
```

Die Großbuchstabenwerte sind zu ersetzende Platzhalter, keine Konten. Das Passwort wird verdeckt abgefragt. Für jede produktive Admin-Anmeldung ist danach ein neuer E-Mail-Code erforderlich. Es gibt kein vorgegebenes Passwort und keinen Freigabecode im Repository.

8. `deploy_check.py` prüfen, echten Mail-/TLS-/Rollen-/Backup-Restore-Test durchführen. Rechtstexte fertigstellen und `LEGAL_READY=1` erst nach fachlicher Freigabe setzen.
9. Eigentümer individuell unter **Zugangsschutz** prüfen und zulassen. Nicht die 67 Parteien pauschal in aktive Konten umwandeln.

Hinweis zur Struktur: Anders als das separate private Deployment-ZIP ist dieses Repository **flach**. `compose.production.yaml` baut deshalb mit `build: .`. Ältere Hintergrunddokumente enthalten teilweise Befehle für ein äußeres Verzeichnis mit `hauskreis/`; für dieses GitHub-Paket gelten die Pfade dieser README.

## Dokumentation

- [Adminzugang und Dateirechte](ADMIN-ZUGANG-UND-DATEIRECHTE.md)
- [Sicherheit / vertrauliche Fehlermeldungen](SECURITY.md)
- [Ausführliche Deployment-Hinweise](DEPLOYMENT-START.md)
- [Alle Kostenarten](ALLE-KOSTENARTEN.md)
- [Wirtschaftspläne 2026/2027](WIRTSCHAFTSPLAENE-2026-2027.md)
- [Beitragshinweise](CONTRIBUTING.md)
- [Drittanbieter-Hinweise](THIRD_PARTY.md)

## Grenzen

Kein unabhängiger Penetrationstest, keine automatische Schwärzung, kein integrierter Virenscanner und keine rechtliche Produktivfreigabe. E-Mail-OTP ist nicht phishing-resistent. Einmalige Eigentümeraktivierung ohne E-Mail ist kein späterer zweiter Faktor. Planwerte sind keine Bankzahlungen und kein Beschlussnachweis.

## Lizenz

Für den eigenen Projektcode wurde in diesem Paket bewusst **keine neue Open-Source-Lizenz festgelegt**. Das Hochladen auf GitHub erteilt nicht automatisch eine allgemeine Nutzungslizenz. Vor öffentlicher Weiterlizenzierung Rechte und gewünschte Lizenz klären. Vorhandene Drittanbieter-Lizenzhinweise bleiben erhalten.


## Railway Hobby: Mailversand ohne SMTP

Neu: **[Resend ueber HTTPS](MAILVERSAND-RESEND.md)** fuer Login-Codes, Aktivierungen, Passwort-Reset und den bestehenden Mail-Worker. Gmail kann weiterhin das Empfangspostfach sein; das Gmail-Passwort wird nicht benoetigt. Resend-Konto, verifizierte eigene Absenderdomain und geheim hinterlegter API-Key sind erforderlich. Kein echter Versand durch dieses Quellcodeupdate. Konfigurationsvariablen: `MAIL_PROVIDER=resend`, `RESEND_API_KEY`, `MAIL_FROM`, `MAIL_SEND_ENABLED=1`; alte SMTP-Freigabe fuer diesen Betrieb auf `0` lassen. Kein Rueckfall auf SMTP bei HTTPS-Fehlern. Manuell angeforderter Test nur ueber `python manage.py test-mail --to "DEINE-ECHTE-EMPFANGSADRESSE"` in der laufenden Server-Console.
