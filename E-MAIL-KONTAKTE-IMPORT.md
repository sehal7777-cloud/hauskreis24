# E-Mail-Adressen aus der privaten Eigentümerliste ergänzen

## Ergebnis der Vorbereitung

Die ergänzte PDF wurde lokal mit der vorhandenen Parteienliste abgeglichen: 67 Parteien, 72 Wohnungen. Namen und Einheitennummern wurden gegengeprüft.

- 52 Parteien mit jeweils einer eindeutigen Kontaktadresse aus der Quelle.
- 13 Parteien ohne E-Mail-Adresse in der Quelle.
- 2 Parteien mit jeweils zwei Adressen. Auf Wunsch bleiben diese ohne ausgewählte Hauptadresse. Beide Varianten stehen nur in der separaten privaten Prüfliste beziehungsweise den Importhinweisen.

Die syntaktische Prüfung einer Adresse ist kein Nachweis ihrer Erreichbarkeit oder Eigentümerberechtigung. Es wurde **keine Nachricht versendet, kein Konto angelegt und kein Zugang freigeschaltet**. Die Live-Website wurde von uns nicht verändert.

## Zwei strikt getrennte Arten von Dateien

### Öffentlicher Programmcode

`Hauskreis-Aktuelles-App-Update.zip` enthält ausschließlich Programmcode und diese Anleitung. Es enthält die vorherigen Oberflächen-/PDF-Korrekturen plus den neuen Kontaktabgleich. Frühere Updatepakete müssen nicht zusätzlich eingespielt werden.

### Private Personendaten – NICHT zu GitHub

Die separat bereitgestellte Datei **`PRIVAT-Eigentuemer-mit-E-Mail.csv`** enthält die tatsächlichen Parteien und Adressen. Sie gehört nur in den geschützten Administratorbereich der Website. Nicht zu GitHub, nicht in Railway-Quellcodedateien und nicht als Gemeinschaftsdokument hochladen.

Die separate `PRIVAT-E-Mail-Zuordnung-Pruefliste.csv` ist nur zur Prüfung, nicht zum Import. Darin sind fehlende/mehrdeutige Adressen gekennzeichnet. Die PDF, diese Dateien und lokale Kopien vertraulich behandeln. Die Quelle ist kein Nachweis, dass Eigentums- oder Kontaktverhältnisse heute noch unverändert sind.

## 1. Aktuelles App-Update einspielen

Vor Wartung bestehende Datenbank und Uploads privat sichern. Bisheriges Railway-Volume, `DATA_DIR=/data`, `SECRET_KEY`, Domain und Resend-Konfiguration unverändert lassen. Keine Datenbank überschreiben.

ZIP entpacken; nicht das ZIP selbst auf GitHub hochladen. Gleichnamige Dateien ersetzen und Änderungen committen.

**Hauptverzeichnis des bestehenden Repositorys – 7 Dateien:**

- `app.py`
- `comparison_module.py`
- `requirements.txt`
- `Dockerfile`
- `pdf_cost_parser.py`
- `pdf_import_module.py`
- `contacts_module.py`

**Im bestehenden GitHub-Ordner `static` – 6 Dateien:**

- `contacts.js`
- `property.js`
- `xy_chart.js`
- `pdf_import.js`
- `ui_refinement.css`
- `ui_refinement.js`

**Im bestehenden GitHub-Ordner `templates`:**

- `index.html`

Jeweils **Add file → Upload files → Commit changes**. `index.html` nicht im Hauptverzeichnis ablegen. Warten, bis Railway den letzten Commit mit allen 14 Programmdateien erfolgreich gebaut und deployt hat. Keine Variablen ändern, nichts unter `/data` löschen. Danach Website neu laden, gegebenenfalls Strg + F5, und als Administrator anmelden.

## 2. Wenn die Eigentümer bereits im Verzeichnis stehen

1. **Eigentümer → E-Mails ergänzen** öffnen, nicht den bisherigen normalen Listenimport.
2. Die private Datei `PRIVAT-Eigentuemer-mit-E-Mail.csv` auswählen.
3. **E-Mail-Zuordnung prüfen** anklicken. Name, Wohnungen, vorhandene und vorgeschlagene Kontaktadresse vergleichen.
4. Nicht sicher zugeordnete Parteien werden nicht geändert. Bei abweichenden Bestandsadressen ist eine eigene Ersetzungsbestätigung nötig. Leere Felder in der Datei löschen keine vorhandenen Adressen.
5. Erst nach Prüfung bestätigen und **Nur Kontaktadressen speichern** wählen.
6. Die Spalte E-Mail kontrollieren. Ein alter Suchfilter kann mit **Eigentümerliste anzeigen** zurückgesetzt werden.

Die Zuordnung verlangt passende Namen und vollständige Einheitennummern; es gibt keine unscharfe Namenszuweisung. Eine zwischenzeitliche Änderung verhindert das Speichern einer veralteten Vorschau. Diese gilt 30 Minuten und ist nur einmal nutzbar.

Der bisherige normale Listenimport überspringt gleiche Quellschlüssel. Deshalb würde einfaches erneutes Importieren darüber vorhandene Adressen nicht ergänzen. Der neue gesonderte Abgleich löst genau diesen Fall.

## 3. Wenn das Eigentümerverzeichnis noch leer ist

Dann zuerst **Eigentümer → Liste importieren** öffnen und dieselbe private Datei `PRIVAT-Eigentuemer-mit-E-Mail.csv` auswählen. Die Vorschau der 67 Parteien samt Einheiten und Kontaktadressen prüfen und erst danach übernehmen. So werden die Parteien einschließlich der 52 eindeutigen Adressen angelegt.

Keine Datenbank und kein Volume austauschen. Der Listenimport erzeugt weder App-Konten noch zusätzliche Stimmen oder Zugangsfreigaben. Bestehende Wohnungshierarchie und ihre Zuordnung müssen separat geprüft bleiben.

## 4. Bewusst NICHT durchgeführt

- Keine Einladungen oder Anmeldecodes verschickt.
- Keine Passwörter angelegt, geändert oder verteilt.
- Keine Zugänge freigegeben und keine bisherigen Anmeldeadressen geändert.
- Keine Änderung an Identitätsprüfung, Stimmrechten oder Eigentumsnachweisen.
- Die 13 fehlenden und zwei unentschiedenen Kontaktadressen bleiben offen; bestehende Adressen werden durch leere Importfelder nicht entfernt.

Eine gespeicherte Kontaktadresse erlaubt noch keine Anmeldung. Die spätere Zugangsfreigabe erfolgt nach gesonderter Prüfung über den bestehenden Zugangsschutz; sie ist ausdrücklich nicht Teil dieses Auftrags.

## Entwicklungsprüfung

136 automatisierte Tests in elf isolierten Suiten sowie vier synthetische Browserchecks bestanden. Der neue Abgleich wurde unter anderem auf Vorschau vor Speicherung, leere Felder, abweichende Bestandsadressen, veraltete Daten, Mehrfachbestätigung und Administratorrechte geprüft. Browsercheck bestätigt: nur Kontaktadresse geändert, keine neuen Benutzer, keine Zugangsfreigaben und kein Versandauftrag.

Keine privaten Namen oder Adressen sind in den Programm-/Testpaketen enthalten. Kein echter Mailversand, kein Zugriff auf die Live-Datenbank. Docker ist hier nicht vorhanden; tatsächlichen Railway-Build nach dem Einspielen prüfen.
