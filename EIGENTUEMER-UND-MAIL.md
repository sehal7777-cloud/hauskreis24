# Eigentümerverzeichnis und E-Mail-Funktion

## Was neu ist

Unter **Eigentümer** gibt es jetzt ein separates Eigentümerverzeichnis neben **App-Konten & Freigaben**. Eigentümerparteien können ohne Konto erfasst werden. Eine E-Mail-Adresse kann hinzugefügt, geändert oder entfernt werden. Sie ist nur für die Administration sichtbar.

- **Eigentümer hinzufügen**: Name/Partei, Objektadresse, Einheiten, optionale Postanschrift und E-Mail; standardmäßig ungeprüft.
- **Liste importieren**: UTF-8-CSV mit Semikolon oder JSON → Vorschau → ausdrückliche Bestätigung → ungeprüfte Parteien.
- **Schreiben**: Nachricht an eine Partei mit hinterlegter E-Mail.
- **E-Mail an alle**: alle eindeutigen hinterlegten Eigentümeradressen, unabhängig von Suchfilter und vorhandenen App-Konten.
- **Versandstatus**: Entwürfe und bestätigte Aufträge; Status pro Einzelmail.

Die ursprüngliche Versandliste enthält **67 Empfängerparteien / 72 Einheiten, aber keine E-Mail-Adressen**. E-Mail-Adressen müssen vor Nutzung ergänzt und geprüft werden. Mehrere Personen oder Wohnungen erzeugen nicht automatisch zusätzliche Stimmen. Die Zahl der Empfängerparteien ist keine rechtlich bestätigte Zahl der Stimmrechte.

## Datenschutz / öffentliche Vorschau

Echte Eigentümerdaten sind NICHT in der öffentlich zugänglichen Vorschau und NICHT im allgemeinen Quellcode-Paket enthalten. Dort bleiben fiktive Kontaktdaten. Import und Live-Mailversand sind serverseitig gesperrt. Bei der Bearbeitung von E-Mail-Adressen werden nur reservierte Testdomains zugelassen. Eine Vorschau in der öffentlichen App ist keine geschützte Umgebung für echte Namen, Postanschriften oder vertrauliche Inhalte.

Die echten Daten wurden auf ausdrücklichen Wunsch in einer **separaten, nicht gestarteten privaten Datenbank** vorbereitet: 67 ungeprüfte Parteien, 9 Hausakten, keine Benutzerkonten, keine Passwörter, keine Stimmfreigaben. Die Datenbank ist Teil eines separaten privaten Übergabepakets, nicht dieses Quellcodes. Der öffentliche Webserver liest sie nicht.

## Importformat

```text
label;address;house;units;email;notes;source_key
Beispielpartei;;Dresdner Straße 2;254/001;;Ungeprüft;quelle:254/001
```

JSON: Liste von Objekten mit denselben Schlüsseln. Maximal 300 Parteien / 1 MB Datei. Namen, Objektadressen und Einheiten sind erforderlich; Postanschrift und E-Mail dürfen fehlen. Eine neue Partei wird immer mit `verified=0` gespeichert. Es werden keine Eigentümerkonten angelegt und keine Wohnungsakten oder Stimmkonten automatisch zugeordnet.

Wiederholter Import mit derselben `source_key` überspringt die bestehende Partei und überschreibt keine inzwischen ergänzte E-Mail. Doppelte Einheitszuordnungen mit 254/… werden abgefangen. Gleiche Namen oder Anschriften werden nicht eigenständig zusammengefasst. Importvorschauen verfallen nach 30 Minuten und werden beim nächsten Import nach spätestens einer Stunde bereinigt. Es gibt keinen PDF-Import in der öffentlichen App.

## Maildienst einrichten

Nur im geschützten Echtbetrieb, nach Prüfung von Absenderberechtigung, Datenschutz und Kontaktzweck:

```dotenv
APP_PREVIEW=0
SMTP_HOST=mail.euer-anbieter.de
SMTP_PORT=587
SMTP_SECURITY=starttls
SMTP_USER=
SMTP_PASSWORD=
MAIL_FROM=
SMTP_SEND_ENABLED=1
```

`MAIL_FROM` muss eine einzelne reine E-Mail-Adresse sein. `SMTP_SECURITY=ssl` mit Port 465 ist ebenfalls möglich. Unverschlüsseltes SMTP ist nicht vorgesehen. Zugangsdaten nur serverseitig, nicht in die App-Oberfläche, Quellcode-ZIPs oder öffentliche Repositories eintragen. SPF/DKIM/DMARC und Versandlimits beim eigenen Anbieter prüfen. Hier wurde kein Anbieter konfiguriert und kein echter Versand durchgeführt.

Der Webprozess versendet nicht während einer HTTP-Anfrage, sondern speichert nach expliziter Bestätigung einen dauerhaften Auftrag in SQLite. Ein separater Worker ist erforderlich:

```bash
python mail_worker.py --watch
```

Alle benötigten Umgebungsvariablen müssen auch für den Worker gesetzt sein. Für einen einmaligen Durchlauf ohne Dauerbetrieb: `python mail_worker.py`.

Docker Compose optional nach Konfiguration starten:

```bash
docker compose up -d --build
docker compose --profile mail up -d mail-worker
```

Ohne Worker bleiben bestätigte Nachrichten in der Warteschlange. Die Konfigurationsanzeige in der App besagt nicht, dass ein Worker tatsächlich läuft.

## Versandverhalten und Grenzen

- Eine eigene Nachricht pro eindeutiger E-Mail-Adresse. Keine anderen Eigentümeradressen in To/CC/BCC.
- Vor Bestätigung: Betreff, Text, Empfänger und Parteien ohne E-Mail werden angezeigt.
- Doppelte Adressen werden pro Auftrag zusammengefasst. Zwei eigenständig neu erstellte Aufträge sind dagegen zwei beabsichtigbare Sendungen.
- Wiederholte Bestätigung desselben Auftrags erzeugt keine zusätzlichen Mailpositionen.
- `accepted` bedeutet ausschließlich: Der SMTP-Server hat die Nachricht angenommen. Keine Zustell-, Lese- oder Zugangsfiktion und kein Nachweis einer wirksamen WEG-Einladung.
- Unklare Zustellung (etwa Verbindungsabbruch) wird nicht automatisch wiederholt. Vor erneutem Auftrag manuell prüfen, um Duplikate zu vermeiden.
- Ein unterbrochener `sending`-Status wird nach zehn Minuten beim nächsten Worker-Schritt als `unknown` markiert.
- Kein Bounce-Webhook, Newsletter-Abmeldesystem, automatischer Wiederversand, Anhänge oder HTML-Tracking. Nur schlichte Textnachrichten.
- E-Mail ersetzt keine erforderlichen alternativen Kontakt-/Zustellwege für Parteien ohne Adresse.

## Tests

`python test_contacts.py`: 8 zusätzliche Integrationstests zu Rechten, Importbestätigung, fehlenden/doppelten Adressen, Header-Validierung, Versandfreigabe, Idempotenz und simuliertem SMTP. Kein Test versendet echte Nachrichten. Zusammen mit den bisherigen Tests: 33 Integrationstests.


## Persönliche Postfächer und gemeinsames Adressbuch

Neue Funktion getrennt vom bestehenden Portal-/Resend-Versand. Siehe [STARTLOGO-UND-EIGENES-POSTFACH.md](STARTLOGO-UND-EIGENES-POSTFACH.md): geprüfte gemeinsame Sichtbarkeit, private OAuth-/App-Passwort-Verbindungen, explizite Empfänger-/Anhangsprüfung, Grenzen und Anbieterregistrierung. Keine neuen Konten oder Zugangsänderungen beim Import. Hausverwaltung erhält keinen Zugang. Original-PDF und private Import-CSV gehören nicht ins Repository. `SECRET_KEY` für verschlüsselte Postfachdaten erhalten; Trennen löscht lokale Verbindung, Anbieterfreigaben separat widerrufen. Kein Live-Anbietertest.
