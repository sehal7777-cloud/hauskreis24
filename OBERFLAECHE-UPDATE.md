# Hauskreis 24 – Oberfläche, Navigation und PDF-Berechnungen

## Stand und Umfang

Dieses kumulative Update enthält auch die zuletzt erstellte PDF-Prüfung. Das vorherige PDF-Update muss nicht zusätzlich eingespielt werden. Bestehender Mailversand, Zugangsrechte und Dateien bleiben erhalten. Keine produktive Datenbank, keine echten Eigentümernamen und keine Original-PDFs sind in diesem Codepaket.

Lokal geprüft, **noch nicht von uns auf Railway installiert**. Wir haben keinen direkten Zugriff auf die Live-Datenbank und können nicht bestätigen, ob dort Eigentümerdaten fehlen oder nur anders angezeigt werden.

## Was verbessert wurde

- Größere, kontrastreiche Schrift, deutlichere Menü-/Uploadsymbole und berührungsfreundliche Schaltflächen.
- Einheitliche helle Hauptschaltflächen mit schwarzer Schrift statt uneinheitlicher schwarzer Knöpfe. Beschriftung „Datei hochladen“ statt „Datei teilen“.
- Mobile Navigation mit Schließen-Taste, Außenklick/-Tippen, Escape, Wischen nach links, Navigation und Rückkehr zur Übersicht über das Logo. Der Hintergrund wird bei geöffnetem Menü abgedunkelt; Tastaturfokus und ausgeblendete Navigation sind berücksichtigt.
- Interaktive Kostenvergleichsdiagramme: Plus/Minus, Zurücksetzen, Pinch mit zwei Fingern, Verschieben mit Finger/Maus, Strg + Mausrad und Tastatur. Der sichtbare Ausschnitt ist auf das Diagramm begrenzt.
- Grafikfeld per Griff rechts unten in Breite und Höhe verändern. Für Touch und Tastatur zusätzlich ein Höhenregler und „Standardgröße“.
- Eigentümerseite startet wieder in der Liste statt in einem alten Konten-/Suchfilter. Anzahl der Parteien und leerer Datenbestand werden ausdrücklich angezeigt. Mobil erscheinen Eigentümer als lesbare Karten statt einer seitlich abgeschnittenen breiten Tabelle.
- Eigentümerverzeichnis, App-Konten, Zugangsfreigaben und Stimmrechte bleiben voneinander getrennt. Keine automatische Konten- oder Stimmfreigabe.
- Bereits gespeicherte Abrechnungen/Pläne können mit „PDF-Zahlen prüfen“ kontrolliert und bestätigt in den Kostenvergleich übernommen werden. Siehe auch `PDF-IMPORT-ANLEITUNG.md` im vollständigen Repository.

## 1. Daten vorher privat sichern

Bestehende Datenbank und Uploads privat und wiederherstellbar sichern. Railway-Volume, `DATA_DIR=/data`, den bisherigen `SECRET_KEY`, Domain und Resend-Einstellungen beibehalten. **Nichts in `/data` löschen oder durch Dateien aus diesem Paket ersetzen.** Keine Sicherung auf GitHub hochladen.

## 2. Code bei GitHub ersetzen

`Hauskreis-Oberflaeche-und-PDF-Update.zip` herunterladen und entpacken. Nicht das ZIP selbst hochladen. Drei Uploadschritte im bestehenden Repository:

### A. Hauptverzeichnis – sechs Dateien

Auf GitHub das Hauptverzeichnis des bestehenden Hauskreis-Repositories öffnen. **Add file → Upload files**, diese sechs entpackten Dateien auswählen, **Commit changes**:

1. `app.py`
2. `comparison_module.py`
3. `requirements.txt`
4. `Dockerfile`
5. `pdf_cost_parser.py`
6. `pdf_import_module.py`

### B. Ordner `static` – sechs Dateien

Auf GitHub den bestehenden Ordner **static** öffnen. Dort **Add file → Upload files**, diese sechs Dateien aus dem entpackten `static`-Unterordner auswählen und committen:

1. `contacts.js`
2. `property.js`
3. `xy_chart.js`
4. `pdf_import.js`
5. `ui_refinement.css`
6. `ui_refinement.js`

### C. Ordner `templates` – eine Datei

Auf GitHub **templates** öffnen und dort `index.html` aus dem entpackten `templates`-Unterordner ersetzen und committen.

`index.html` gehört nicht ins Hauptverzeichnis! `ui_refinement.js` und die anderen Dateien aus Schritt B gehören ausschließlich nach `static`.

### D. Railway

Den erfolgreichen Build/Deploy des **letzten Commits mit allen 13 Programmdateien** abwarten. Ein Neustart des alten Images genügt nicht. Das neue Image muss unter anderem die PDF-Abhängigkeit installieren.

Keine neuen Variablen nötig. Mailversand, API-Schlüssel und `SECRET_KEY` unverändert lassen. Danach auf der Website neu anmelden und gegebenenfalls **Strg + F5** drücken.

## 3. Eigentümerliste prüfen – private Daten nicht mit Code vermischen

Im Administrationskonto **Eigentümer** öffnen:

- Bei vorhandenen Parteien **Eigentümerliste anzeigen** wählen; das löscht einen alten Suchfilter und wechselt von App-Konten zurück zur vollständigen Liste.
- Bei **„Noch keine Eigentümerliste in dieser Installation“** ist die vom Server gelieferte Liste leer. Das bedeutet nicht automatisch, dass Daten gelöscht wurden. Falsche Installation/falsches Volume beziehungsweise eine noch nicht importierte Liste kommen ebenfalls infrage. Keine neue Datenbank anlegen und kein Volume wechseln.
- Der Datei-Upload eines Eigentümer-PDFs ist keine Übernahme in die Eigentümertabelle.

Die bereits aufbereitete private CSV mit 67 Parteien wird **separat**, außerhalb dieses Codepakets, bereitgestellt. Sie enthält personenbezogene Daten.

### Nur wenn die echte Liste fehlt: privaten Import prüfen

1. Die separate Datei `PRIVAT-Eigentuemer-Import.csv` sicher herunterladen. **Niemals zu GitHub, Railway-Quellcode oder Gemeinschaftsdokumenten hochladen.**
2. Auf der geschützten Website als Administrator **Eigentümer → Liste importieren** öffnen.
3. Diese CSV auswählen und **Importvorschau erstellen** wählen.
4. Alle Namen, Anschriften und Einheiten prüfen. 67 Parteien stehen nicht für 67 Wohnungen: Die Gemeinschaft umfasst 72 Wohnungen; mehrere Wohnungen können derselben Partei gehören. Die Liste ist ein vorhandener Quellstand, kein Nachweis des heutigen Eigentums. Zwischenzeitliche Änderungen gesondert prüfen.
5. Nur nach erfolgreicher Prüfung bestätigen. Bereits vorhandene Quellschlüssel werden übersprungen; widersprüchliche vorhandene Wohnungszuordnungen müssen manuell geprüft werden. Nicht mehrfach blind importieren.
6. Danach die Liste und die Anzahl kontrollieren. Neue Parteien bleiben ungeprüft. E-Mail-Adressen, Wohnungs-/Kontenzuordnung, Identitätsprüfung und Freigabe bleiben gesonderte Administrationsaufgaben. Es werden keine Passwörter, Konten oder zusätzlichen Stimmen erzeugt.

Die private CSV ist absichtlich nicht im öffentlichen Update- oder GitHub-Gesamtpaket enthalten. Sie muss nicht an andere Eigentümer verteilt werden.

## 4. Zahlen aus vorhandenen PDFs übernehmen

**Dokumente → PDF-Zahlen prüfen**. Vorhandene WEG-Hausgeldabrechnung oder Wirtschaftsplan auswählen, auswerten, Jahr/Spalten/Wohnung am Original prüfen. WEG-Gesamtspalte und persönlichen Anteil bewusst getrennt auswählen und bestätigen.

Abrechnung 2024/2025 und Plan 2026/2027 einzeln prüfen. Anschließend im Kostenvergleich Jahr beziehungsweise „Alle Jahre“ und Kostenart wählen. Persönliche Ist-Kennzahlen erscheinen zusätzlich im Wohnungsspiegel. Pläne werden nicht als Ist-Kontozahlungen gespeichert.

Scans, unbekannte Layouts, unklare Jahre oder unpassende Kontrollsummen werden nicht übernommen. Heizkosten-Einzelbelege, Reparatur- und Rücklagen-Kontolisten sind keine zusätzliche WEG-Jahresabrechnung und werden nicht doppelt addiert. WEG-Gesamtbeträge werden nicht pauschal auf Häuser oder Wohnungen verteilt. Persönliche Originale werden durch die Freigabe anonymisierter Gesamtzahlen nicht veröffentlicht.

## Prüfstand

131 automatisierte Tests in elf isolierten Suiten. Drei synthetische Browserchecks: PDF-Übernahme, bestehender OTP-/Offline-/Uploadschutz sowie neue Navigation/Eigentümeransicht/Diagrammgesten. Zusätzlich responsive Breiten 360, 390, 768, 900, 1024 und 1440 Pixel geprüft. Pinch-Berechnung per Touch-Pointer-Ereignissen sowie Mausziehen und Größenänderung geprüft; kein physisches Smartphone hier getestet.

Keine echten E-Mails verschickt, keine Live-Datenbank verändert, keine privaten Unterlagen in den Code exportiert. Docker ist lokal nicht vorhanden; den tatsächlichen Railway-Build prüfen. Eine erfolgreiche lokale Prüfung ersetzt nicht die Kontrolle nach dem Einspielen.
