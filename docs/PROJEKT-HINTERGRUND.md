> **GitHub-Paket:** Dieses Repository ist flach aufgebaut (Dockerfile im Hauptverzeichnis). Private Daten sind NICHT enthalten. Für Startbefehle und die geänderten Compose-Pfade gilt zuerst `README.md`. Historische Hinweise auf ein äußeres Deployment-Verzeichnis mit `hauskreis/` beziehen sich auf das getrennte private Übergabepaket.

> Historische Entwicklungsnotizen. Für Installation und aktuelle Rechte gilt die README im Repository-Hauptverzeichnis.

> **Aktueller Produktivstand:** `DEPLOYMENT-START.md` ist für die neue geschützte Installation maßgeblich. Login zuerst, geprüfte E-Mail + OTP, eingeschränkte Verwaltungsrolle und Belegprüfung. Die weiter unten beschriebene öffentliche Demo ist strikt vom echten Datenbestand getrennt.

# Hauskreis
## Ein gemeinsamer Ort für eure WEG · Version mit Wohnungsspiegel

**Entwicklungsstand: funktionsfähige erste Web-App mit serverseitiger Datenhaltung und Berechtigungen. Noch keine freigegebene Produktivplattform oder rechtlich geprüfte Beschlusssoftware.**

Für eine gemeinsame deutsche WEG, zunächst mit 72 geplanten Wohneinheiten und einer **ungeprüften Sollzahl von 67 Stimmrechtseinheiten**. Diese Zahlen sind konfigurierbar und keine Feststellung eurer tatsächlichen Rechtslage.

### Neu: WEG-Gesamtübersicht

Die Live-Vorschau zeigt jetzt nach ausdrücklicher Freigabe echte bereinigte WEG-Gesamtzahlen, ohne persönliche Abrechnungs- oder Plananteile. Siehe `WEG-GESAMTUEBERSICHT.md`. Der bereitgestellte Gesamtdatensatz liegt separat unter `freigegebene_daten/weg_gesamt.json`; neue Installationen veröffentlichen ihn nicht automatisch.

### Neu: Wohnungsspiegel

Siehe `WOHNUNGSSPIEGEL.md` für Bedienung, Zugriffsschutz und Grenzen. Jede Wohnung hat eine eigene Akte mit Maßnahmen, Kostenstufen, Jahreswerten, Dokumenten und A4-Export. Die Beispielakten sind vollständig erfunden; die hochgeladene echte Eigentümerliste ist nicht enthalten.

### Bereits implementiert
- Responsive deutschsprachige Oberfläche für Handy, Tablet und Desktop.
- Registrierung mit vollständigem Namen, Anschrift, E-Mail und Passwort (mindestens 12 Zeichen).
- Anmeldung, Abmeldung und manuelle Freigabe durch Administration.
- Getrennte Konten und Stimmrechtseinheiten; genau ein berechtigtes Stimmkonto je Einheit.
- Ein Eigentümer mit mehreren Wohnungen kann einer gemeinsamen Stimmrechtseinheit zugeordnet werden.
- Diskussionsthemen und Antworten für alle freigegebenen Konten.
- Ja / Nein / Enthaltung mit Frist, namentlicher Erklärung und Schutz vor Doppelabgabe.
- Eingefrorener Antrag und eingefrorenes Stimmrechtsverzeichnis je Verfahren.
- Kein Überschreiben abgegebener Stimmen über die App.
- Persönliche Stimmerklärung als PDF und administrativer A4-Ergebnisbericht mit Antrag, Zählung, offen gebliebenen Stimmen und namentlichem Anhang.
- Dokumentupload bis 15 MB: Freigabe an alle oder einzelne Konten. Zugriff wird beim Download geprüft.
- Passwort-Reset: kurzlebiger, einmaliger, gehasht gespeicherter Token; Versand über eigenen SMTP-Dienst. Alte Sitzungen werden nach Passwortänderung ungültig.
- Aktivitätsprotokoll mit CSV-Export (nicht extern manipulationssicher).
- SQLite-Datenbank und zugriffsgeschützter Dateiordner außerhalb von `static/`.
- CLI für erste Administration und Backups.
- Integrationstests für Berechtigungen, Registrierung, Stimmabgabe, PDF, Fristen und Passwort-Reset.

## Vorschau ausprobieren

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
APP_PREVIEW=1 python app.py
```

Dann im Browser `http://localhost:3000` öffnen. Die Oberfläche öffnet automatisch eine **fiktive Administration**. Im Kontomenü unten links kannst du zwischen Administration und Eigentümerkonto wechseln oder dich abmelden und die Registrierung ansehen.

Vorschaumodus erzeugt 8 erfundene Eigentümerparteien, 9 fiktive Wohnungsakten, Beispielmaßnahmen und Abrechnungswerte, 2 unverbindliche Meinungsbilder, 3 Themen und Beispieldokumente. Die geplanten 67 Eigentümer werden ausdrücklich **nicht als echte, bereits geprüfte Mitglieder simuliert**.

**Öffentliche Vorschau: Jede Person mit Zugriff kann die Demo-Administration benutzen. Keine echten personenbezogenen Daten, Passwörter oder vertraulichen Dokumente eingeben. Formelle Verfahren sind im Vorschaumodus auch serverseitig gesperrt.**

## Echter Betrieb: technische Einrichtung

Nicht einfach die Vorschau-Datenbank weiterverwenden. Die Lieferung enthält keine Zugangsdaten zu einem Hosting- oder E-Mail-Anbieter und richtet keinen externen Dienst automatisch ein.

### 1. Getrennte Umgebung

Python 3.12 oder neuer unter Linux, dauerhaftes Datenverzeichnis mit restriktiven Rechten, eigener Hostname mit HTTPS, Reverse Proxy und Gunicorn. Ein kleiner einzelner EU-Server kann für diese Gruppengröße genügen; Anbieter, Datenschutzverträge und Zugriffsschutz sind vorab zu prüfen. SQLite hier nur auf lokalem persistentem Datenträger, nicht über Netzwerkfreigaben und nicht in einer Mehrserver-Topologie betreiben.

```bash
export APP_PREVIEW=0
export DATA_DIR=/srv/hauskreis-data
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(48))')"
export PUBLIC_URL=https://eure-eigene-domain.de
# SECRET_KEY danach in geschützter Serverkonfiguration dauerhaft speichern.
python manage.py create-admin --email admin@eure-eigene-domain.de --name "Vorname Nachname" --address "Vollständige Anschrift"
gunicorn --bind 0.0.0.0:3000 --workers 1 --threads 4 --timeout 60 app:app
```

Produktive Cookies sind `Secure`, `HttpOnly`, `SameSite=Lax`. Deshalb funktioniert die Anmeldung im Echtbetriebsmodus nur über **HTTPS**. Port 3000 nicht ungeschützt ins Internet freigeben; Reverse Proxy verwenden. Öffentliches Registrieren ist möglich, öffnet aber ohne manuelle Freigabe keinerlei Gemeinschaftsdaten.

`.env.example` enthält die Konfigurationsnamen. Diese Datei wird vom Python-Programm nicht automatisch geladen; entweder über den Prozessmanager laden oder Docker Compose verwenden. Echte Geheimnisse niemals in GitHub einstellen.

### 2. Passwort-Reset per E-Mail

Benötigt einen echten SMTP-Dienst mit STARTTLS:

- `SMTP_HOST`
- `SMTP_PORT` (Standard 587)
- `SMTP_USER`
- `SMTP_PASSWORD`
- `MAIL_FROM`
- `PUBLIC_URL` (feste eigene HTTPS-Adresse, niemals aus unkontrolliertem Host-Header ableiten)

Ohne `SMTP_HOST` zeigt die App ausdrücklich an, dass kein Versand eingerichtet ist. Keine simulierte Erfolgsmeldung. Konfiguration und End-to-End-Zustellung selbst testen, SPF/DKIM/DMARC und AV-Vertrag beim Anbieter prüfen. Nur implizites TLS auf Port 465 wird in dieser Version nicht unterstützt.

### 3. Eigentümer und Rechte einrichten

1. Gemeinschaftsname, echte Anschrift und geprüfte Sollzahl in **Verwaltung** eintragen.
2. Aktuelles Eigentümerverzeichnis und Gemeinschaftsordnung fachlich prüfen.
3. Unter **Eigentümer → Stimmrechtseinheit anlegen** Eigentümer korrekt zusammenfassen.
4. Mitglieder registrieren sich selbst.
5. Identität und Berechtigung außerhalb der App prüfen; unter **Zuordnen** Konto freigeben.
6. Pro Stimmrechtseinheit genau ein dokumentiert berechtigtes Stimmkonto zuweisen. Weitere gemeinsam Berechtigte können Konten ohne eigene Stimmabgabe bekommen.
7. Zunächst mit einem unverbindlichen Meinungsbild und einem unkritischen Dokument testen.

Es gibt keine automatische Eigentums- oder Ausweisprüfung und keinen automatisierten Registerabgleich. Eine allgemeine Vollmachtsverwaltung ist nicht implementiert. Ungeprüfte Stimmrechtsverzeichnisse oder komplizierte Eigentümerkonstellationen nicht eigenständig als rechtlich richtig behandeln.

### 4. Formelle Verfahren – eingeschränkter Umfang

Die App stellt technisch ein Umlaufverfahren mit **Allzustimmungsprüfung** bereit. Vor Eröffnung müssen Sollzahl und verifizierte Stimmrechte übereinstimmen, jede Einheit genau ein Stimmkonto haben, und die Administration muss einen Prüfvermerk eingeben. Die App kann die Richtigkeit dieser Bestätigungen nicht nachprüfen. Während eines offenen formellen Verfahrens werden Stimmkontenzuordnungen gesperrt.

**Nicht implementiert:** Mehrheitsumlauf aufgrund eines Absenkungsbeschlusses, Versammlungsmodus, MEA-/Objektprinzip, Kandidatenwahl mit mehreren Optionen, geheime Wahlen, Stimmverbote pro Antrag, automatische Vollmachtsprüfung, Zustell-/Zugangsnachweise an alle Eigentümer, rechtliche Feststellung/Verkündung und rechtskonforme Beschluss-Sammlung. In diesen Fällen ist die App anzupassen bzw. anderweitig zu ergänzen. Nicht allein mit dieser Version einen Verwalterwechsel vollziehen.

Eine neue Diskussion ist kein formeller Antrag. Ein Ja/Nein-Meinungsbild ist keine Abberufung oder Bestellung. Abberufung und Vertragsbeendigung sind getrennt zu behandeln. Ein formelles Verfahren wird erst nach Fristende geschlossen. Der Bericht enthält stets einen Rechtsprüfungsvorbehalt; keine automatische Behauptung „rechtswirksam beschlossen“.

**Quellen:**
- https://www.gesetze-im-internet.de/woeigg/__23.html
- https://www.gesetze-im-internet.de/woeigg/__25.html
- https://www.gesetze-im-internet.de/woeigg/__26.html
- Für Textform zusätzlich § 126b BGB prüfen.

Vor realer formeller Nutzung müssen insbesondere eine speicherbare Textformerklärung, Zugang, Stimmrechte und Bekanntgabe im konkreten Verfahren juristisch geprüft werden. Der eigene PDF-Download allein ist kein universeller Rechtswirksamkeitsnachweis.

### 5. Datenschutz und Sicherheit vor dem Start

Die Rechtliches-Seite enthält **Hinweise und offene Pflichtangaben**, keine fertige Datenschutzerklärung. Vor Einsatz mit echten Daten vervollständigen:
- Verantwortliche WEG, Kontakt, Rechtsgrundlagen, Zwecke, Empfänger, Speicherdauer und Rechte.
- AV-Verträge und ggf. internationale Datentransfers, Aufbewahrungs- und Löschkonzept.
- Berechtigung der Administration zum Betrieb und zur Verarbeitung namentlicher Stimmen.
- HTTPS, sichere Passwörter, unabhängige Sicherheitsprüfung und Updates.
- Kein Virenscan eingebaut; Uploadprüfungen, Speicherquoten, Malware-Scanner und weitere Rate-Limits vor breiter Veröffentlichung ergänzen.
- Kein MFA und keine E-Mail-Verifikation eingebaut; manuelle Identitätsprüfung ist zwingend. Für sensibles Produktivsystem MFA ergänzen.
- Keine Konto-Lösch-, Sperr- oder Datenkorrekturverwaltung per Oberfläche. Ein geregelter administrativer Prozess ist erforderlich; für den Regelbetrieb ergänzen.
- Protokoll und Datenbank sind für Serveradministratoren veränderbar, also kein revisionssicheres Beweisarchiv.
- Keine pauschale Auskunft „DSGVO-konform“ oder „rechtssicher“ ableiten.

Stimmen sind **nicht geheim**. Nur Administration bekommt den Bericht mit namentlichem Anhang. Mitglieder sehen eigene Stimmerklärung und aggregierte Zahlen; freigegebene Mitglieder sehen außerdem die Namen anderer freigegebener Mitglieder, aber keine globale E-Mail-/Adressliste. Dokumentberichte können durch die Administration erneut geteilt werden; dabei Zweckbindung und datenschutzrechtliche Berechtigung prüfen.

### 6. Backups und Wiederherstellung

```bash
python manage.py backup --output /sicherer-backup-ordner/hauskreis-2026-12-01.tar.gz
```

Das Werkzeug nutzt SQLite-Online-Backup und nimmt Uploads hinzu (Dateien sind in dieser Version nur ergänzend, nicht löschbar). Für einen eindeutig ruhenden Stand den Dienst während Sicherungen stoppen. Sicherungsarchiv enthält personenbezogene Daten: verschlüsselt und räumlich getrennt speichern. `SECRET_KEY` separat sichern. Regelmäßig Wiederherstellung testen.

Wiederherstellung: Dienst stoppen, frischen leeren `DATA_DIR` anlegen, vertrauenswürdiges Archiv dort entpacken, Dateirechte für den App-Benutzer setzen und Dienst wieder starten. Keine beliebigen fremden Archive entpacken. Für Datenschutzmaßnahmen auf Datenbankebene zuerst fachlich abgestimmte Sicherung und Aufbewahrung berücksichtigen.

## Tests

```bash
python test_app.py
python test_property.py
```

Die Integrationstests verwenden eine temporäre, getrennte Datenbank mit Testdaten. Browser-Smoke-Test zusätzlich für Desktop und mobile Ansicht mit Playwright durchgeführt. SMTP-Zustellung und echte Eigentumsprüfung wurden mangels externer Dienste nicht getestet.

## Architektur

- `app.py`: Flask-API, SQLite-Schema, Rechte, Abstimmungen, PDFs, SMTP.
- `property_module.py`: Wohnungsakten, Maßnahmen, Centbeträge, Kostenanteile, Jahreswerte und wohnungsbezogene Dokumentrechte.
- `static/property.js`, `static/property.css`: Wohnungsspiegel-Oberfläche.
- `test_property.py`: zusätzliche Zugriffsschutz- und Finanzdatentests.
- `templates/index.html`: Einstieg.
- `static/app.js`: Oberfläche ohne externe JS-Abhängigkeiten.
- `static/style.css`: responsive Gestaltung, keine externen Schriftarten.
- `manage.py`: erste Administration und Sicherung.
- `test_app.py`: Integrationstests.
- `Dockerfile`, `compose.yaml`, `Caddyfile.example`: Bereitstellungsgrundlage, noch individuell zu konfigurieren.

Die Quellcode-Lieferung enthält bewusst **keine Vorschau-Datenbank, Sitzungsgeheimnisse, SMTP-Zugangsdaten oder privaten Uploads**.

## Eigentümer und E-Mail

Neu: getrenntes Eigentümerverzeichnis, optionale E-Mail-Kontakte, bestätigter Listenimport, Einzelmail und Sammelauftrag mit Vorschau. Der direkte Versand benötigt eigenen SMTP-Dienst und Mail-Worker. Siehe **EIGENTUEMER-UND-MAIL.md**. Echte Eigentümerdaten gehören nicht in die öffentliche Vorschau und sind nur im separat übergebenen privaten Paket enthalten.

## Haus → Wohnung → Kosten

Der Wohnungsspiegel ist jetzt hierarchisch angeordnet: neun Häuser, darunter jeweils acht Wohnungen. Anklicken öffnet Einzelkosten und Kontowerte; fehlende Werte sind „Nicht erfasst“. Echte Eigentümer-/Einzelwerte bleiben im privaten Paket. Siehe `HAUS-UND-WOHNUNGSSTRUKTUR.md`.

## Klare Auswahl & geprüfte Nummern

Gebäude-Dropdown → darunter nur dessen Wohnungen → rechts die gewählte Wohnung. Die ursprünglichen Nummern 1–72 ersetzen die lokale Zählung. Schrift schwarz; Dateien per integriertem PDF-/Textbetrachter öffnen. Siehe `ZUORDNUNG-GEPRUEFT.md`.

## Jahresarchiv und Kostenvergleich

Der Wohnungsspiegel beginnt jetzt mit **Jahr → Gebäude → Wohnung**. Über **Jahr ergänzen** können alte und künftige Jahre vorbereitet werden. Die eigene Seite **Kostenvergleich** zeigt Diagramme und Tabellen nach Jahren, Gebäuden oder Wohnungen, mit getrennten Ist-/Planwerten und sichtbarer Datenabdeckung. Details: `KOSTENVERGLEICH-UND-JAHRESARCHIV.md`.

### Echte X-/Y-Diagramme

Der Kostenvergleich enthält nun eine beschriftete X-/Y-Achse mit Euro-Skala: Jahreswerte als Punkte und Linien, Gebäude/Wohnungen als senkrechte Säulen. Fehlende Werte bleiben Lücken. Punkt-/Säulenauswahl zeigt Quellen, SVG-Export ist möglich.


## Ergänzung 2024

2024 ist jetzt als geprüftes Abrechnungsjahr verfügbar: 26 Kostenpositionen, 46 bereinigte Reparaturen und 13 Buchungen des Kontos „Reparaturen aus Rücklage“. Die WEG-Gesamtübersicht bietet eine Jahresauswahl und jahresbezogene Exporte. Im X-/Y-Kostenvergleich sind 2024 und 2025 als belegte Jahreswerte mit Linie sichtbar. Wichtig: Kostenblöcke und Abrechnungssumme einschließlich Netto-Rücklage getrennt vergleichen. Einzelwerte und Originale ausschließlich privat. Details: `2024-IMPORT-UND-VERGLEICH.md`.


## Sicherheits- und Belegausbau

Neue Module: `secure_access.py` (Zulassung, E-Mail-OTP, serverseitig widerrufbare Sitzungen), `evidence_module.py` (bereinigtes Prüfbuch und Belegverknüpfung), `legal_module.py` (konfigurierbare öffentliche Rechtstexte), `static/secure_ui.*` (Anmeldung und Prüfansichten). Im Produktivmodus werden Registrierung/Login/Reset über den Sicherheitslayer abgewickelt. Der Vorschaumodus darf nicht mit einem privaten Dokumentmanifest gestartet werden; die App verweigert dies.

`test_secure_access.py` prüft den echten Produktiv-Authentifizierungspfad mit simuliertem Mailtransport. Ältere Komponententests isolieren den separat getesteten OTP-Layer ausdrücklich über `test_support.py`; dieses Testhilfsmodul wird nicht ins Produktionsimage kopiert. `test_evidence.py` prüft Belegrechte und Prüfhistorie. Optionale private Browsertests verlangen eine lokale vertrauliche Datenkopie und verändern nie den ausgelieferten privaten Bestand.

Siehe `DEPLOYMENT-START.md`, `.env.production.example`, `compose.production.yaml` und `deploy_check.py`. Die neue Compose-Datei ist auf das vollständige private Deployment-Paket mit `hauskreis/` und `private-data/` als Geschwisterverzeichnissen ausgelegt. Sie ersetzt die frühere Demo-/Leervolumen-Anleitung, wenn der echte vorbereitete Datenbestand verwendet wird.


## Alle Kostenarten im Vergleich

Neu: 37 Ist- und 34 Plan-Kennzahlen, gegliederte Kostenarten-Auswahl mit Suche und Schnellwahltasten. Alle vorhandenen Abrechnungs-/Planpositionen sind einzeln vergleichbar; Bezeichnungen werden quellentreu zugeordnet. Fehlende Positionen bleiben fehlend. Einzelwerte nur soweit dokumentiert und für das Konto freigegeben. Details: `ALLE-KOSTENARTEN.md`.


## Ergänzung: Wirtschaftsplan 2026 und Vergleich mit 2027

Der geprüfte Wirtschaftsplan 2026 ist nun zusätzlich verfügbar. Jahresauswahl für Pläne in der WEG-Gesamtübersicht, eigenständiger Plan-PDF-Export und Plan-Vergleichslinie 2026/2027. Die erneut bereitgestellte Datei 2027 ist byteidentisch und wird nicht doppelt erfasst. Details: `WIRTSCHAFTSPLAENE-2026-2027.md`.


### Test-Abhängigkeiten

Für alle automatisierten Tests: `pip install -r requirements-test.txt`. Für optionale Browsertests zusätzlich `playwright install chromium --with-deps`. PDF-Auswertung in Tests und Playwright werden nicht für den normalen App-Betrieb benötigt.


## Adminrechte, eigene Uploads und persönliche Einmalfreigabe

Aktueller Stand: Eigentümer dürfen Gemeinschaftsdateien und eigene Unterlagen nach ihren Rechten hochladen und eigene Uploads löschen. Die Hausverwaltung hat ausschließlich den PDF-Rechnungseingang mit eigenem Status; keine Löschung und keine anderen Bereiche. Siehe `PREMIUM-PORTALE-UND-RECHNUNGEN.md`. Nur der Admin darf fremde Uploads löschen, Namen/Jahr korrigieren und gemeinsame Prüfstände/Zuordnungen ändern. Identische Dateien werden per Inhaltsprüfsumme abgewiesen. Geprüfte Eigentümer ohne E-Mail erhalten einen persönlich übergebenen Einmal-Aktivierungscode; Admin bleibt Passwort + E-Mail-OTP. Anleitung und Sicherheitsgrenzen: `ADMIN-ZUGANG-UND-DATEIRECHTE.md`.
