# Korrektur: Zahlen aus vorhandenen PDFs übernehmen

## Was dieses Update behebt

Der bisherige Datei-Upload speichert Dokumente, überträgt ihre Zahlen aber nicht in die Berechnungen. Dieses Update ergänzt eine **zweistufige PDF-Auswertung mit Administrator-Prüfung** für vorhandene Dokumente.

**Das Update ist lokal geprüft, aber von uns nicht auf deiner Website installiert.** Es greift nicht auf Railway oder dein GitHub-Konto zu. Deine bereits gespeicherten Dateien bleiben erhalten. Es ist keine neue Datenbank und kein erneuter Dokumenten-Upload nötig.

Die bestehende Resend-Konfiguration bleibt unverändert.

## 1. Bestehende Installation sichern

Vor dem Update eine private, wiederherstellbare Sicherung des bestehenden Datenbestands einschließlich Datenbank und Uploads erstellen. Eine Sicherung enthält personenbezogene Daten und gehört weder auf GitHub noch in diesen Chat. Vorhandenes Railway-Volume, `DATA_DIR=/data`, den bisherigen `SECRET_KEY` und deine Mail-/Domain-Einstellungen beibehalten. **Nichts unter `/data` löschen oder durch Dateien aus dem Update ersetzen.**

## 2. Kleines Update bei GitHub einspielen

`Hauskreis-PDF-Berechnungen-Update.zip` herunterladen und entpacken. **Nicht das ZIP selbst hochladen.** Es enthält sechs Dateien im Hauptverzeichnis, zwei Unterordner mit jeweils einer Datei sowie diese Anleitung.

### A. Sechs Dateien im Repository-Hauptverzeichnis ersetzen/ergänzen

Im bestehenden Hauskreis-Repository auf **Code → Add file → Upload files** gehen. Nur diese sechs Dateien aus dem entpackten Paket auswählen und mit **Commit changes** speichern:

- `app.py`
- `comparison_module.py`
- `requirements.txt`
- `Dockerfile`
- `pdf_cost_parser.py` (neu)
- `pdf_import_module.py` (neu)

### B. JavaScript im Ordner `static` ergänzen

Auf GitHub den bestehenden Ordner **static** öffnen. Dort **Add file → Upload files** wählen und `pdf_import.js` aus dem entpackten Unterordner `static` hochladen. Mit **Commit changes** speichern.

### C. Vorlage im Ordner `templates` ersetzen

Auf GitHub den bestehenden Ordner **templates** öffnen. Dort **Add file → Upload files** wählen und `index.html` aus dem entpackten Unterordner `templates` hochladen. Mit **Commit changes** speichern.

**Wichtig:** `index.html` gehört nach `templates/index.html`, nicht ins Hauptverzeichnis. `pdf_import.js` gehört nach `static/pdf_import.js`.

### D. Railway neu bauen lassen

Warten, bis Railway den **letzten Commit einschließlich aller acht Programmdateien erfolgreich gebaut und deployt** hat. Ein bloßer Neustart des alten Images reicht nicht, da mit `pypdf` eine neue Python-Abhängigkeit installiert wird. Bei fehlender automatischer GitHub-Anbindung den aktuellen Commit neu deployen/builden.

Keine Umgebungsvariable ändern, keine Datenbank zurücksetzen, kein neues Volume anlegen. Die zusätzlichen Importtabellen werden beim Start angelegt; vorhandene Tabellen werden nicht geleert.

## 3. Auf der Website Zahlen übernehmen

1. Als **Administrator** anmelden, einschließlich E-Mail-Code.
2. Die Seite gegebenenfalls mit **Strg + F5** neu laden.
3. **Dokumente → PDF-Zahlen prüfen** öffnen. Der Knopf steht auch im **Kostenvergleich**.
4. Eine bereits hochgeladene **WEG-Hausgeldabrechnung** oder einen **Wirtschaftsplan** auswählen und **PDF auswerten** anklicken.
5. Erkannte Zahlen mit **Original zum Prüfen öffnen** vergleichen. Kontrollieren: Kalenderjahr, Abrechnung oder Plan, Gesamtspalte, persönlicher Anteil und Wohnungszuordnung. Die Prüfansicht ist nur für den Administrator.
6. Zielbereiche bewusst ankreuzen:
   - **WEG-Gesamtspalte:** nur anonymisierte Gemeinschaftsbeträge werden für den Kostenvergleich freigegeben. Persönliche Originaldateien werden dadurch nicht freigegeben.
   - **Ihr Anteil:** nur für die im Dokument eindeutig erkannte und im Wohnungsspiegel vorhandene Wohnung. Zugriff behalten nur berechtigte Konten und Administrator. Steht dort die falsche Wohnung, abbrechen und zuerst die Zuordnung korrigieren.
7. Abweichende vorhandene Werte werden angezeigt. Nur nach Prüfung das **Ersetzen** bestätigen. Es wird ersetzt, nicht hinzuaddiert.
8. Die Prüfung bestätigen und **Bestätigte Werte übernehmen** anklicken.

Danach öffnet sich der **Kostenvergleich mit dem erkannten Jahr und der passenden Datenart**. Persönliche Ist-Kosten erscheinen zusätzlich im Wohnungsspiegel. Planwerte bleiben getrennt von den Ist-Kontodaten.

Die Abrechnungen 2024 und 2025 sowie die Pläne 2026 und 2027 jeweils einzeln prüfen und bestätigen. Danach im Kostenvergleich **Alle Jahre** wählen, um die jeweilige Kennzahl über die Jahre zu vergleichen. Für Hausmeister, Heiz-/Wasserkosten und andere Positionen die gewünschte Kostenart auswählen. Planung und Abrechnung bleiben separate Ansichten.

## Grenzen – keine erfundenen Berechnungen

- Unterstützt werden die geprüften textbasierten Hausgeldabrechnungs-/Wirtschaftsplan-Layouts mit Gesamt- und Anteilsspalte. Ausgewertet wird der Kostenblock auf den ersten zwei PDF-Seiten, nicht jede beliebige PDF-Tabelle.
- Scans ohne Text, verschlüsselte PDFs, unklare Jahre, unbekannte Kostenzeilen, doppelte Positionen oder nicht passende Kontrollsummen führen **nicht** zur Übernahme.
- Heizkosten-Einzelabrechnungen, Reparatur-Kontolisten, Rücklagen-Kontolisten und Eigentümerlisten sind keine zweite WEG-Jahresabrechnung. Diese Dateien bleiben verfügbar, werden von dieser Funktion aber nicht als zusätzliche Jahreskosten importiert. Insbesondere Heiz-/Wasserkosten nicht nochmals zur Abrechnungssumme addieren.
- Ein WEG-Gesamtbetrag wird nicht auf neun Häuser oder 72 Wohnungen verteilt. Gebäudesummen bleiben fehlend/unvollständig, bis entsprechende belegte Daten vorliegen.
- Nur eindeutig aus der Anteilsspalte erkennbare Wohnungswerte werden übernommen. Kontozahlungen, Rückstände, Guthaben und Banknachweise werden nicht aus Kostenpositionen erfunden.
- Wiederholte Bestätigung derselben Beträge verdoppelt keine Kosten. Vorschauen laufen nach 30 Minuten ab; bei zwischenzeitlichen Änderungen muss erneut geprüft werden.
- Quelle, PDF-Seite beziehungsweise berechnete Summe, Datei-Prüfsumme und Bestätigung werden intern verknüpft. Die Auswertung erfolgt lokal auf dem Server, ohne externen KI-/OCR-Dienst.
- Eine spätere manuelle Änderung eines freigegebenen WEG-Importwerts nimmt diese einzelne Kennzahl aus der automatischen Gemeinschaftsfreigabe; für eine erneute PDF-Freigabe wieder prüfen und bestätigen.
- Detailfunktionen der bisherigen statischen Gesamtübersicht/deren Exporte werden durch diesen Import nicht neu aufgebaut. Die übernommenen Werte stehen im **Kostenvergleich**, persönliche Ist-Kennzahlen zusätzlich im **Wohnungsspiegel**.

## Prüfergebnis der Entwicklung

- 131 automatisierte Tests in elf getrennten Testsuiten bestanden.
- Synthetischer Browsercheck für PDF-Prüfung, getrennte Spalten und Zielbereiche, mobile Prüfansicht, Bestätigung und sichtbaren Abrechnungs-/Planvergleich bestanden.
- Bestehender Browsercheck für Admin-E-Mail-Code, Offline-Einladung und Upload-Berechtigungen ebenfalls bestanden.
- Die vorhandenen passenden Abrechnungen/Pläne wurden lokal gegen bekannte Gesamtwerte geprüft. Originale, persönliche Auswertungstexte und Datenbanken sind **nicht im Update enthalten**.
- Kein lokaler Docker-Build möglich (Docker hier nicht vorhanden). Build-/Browserprüfungen sind im vollständigen Repository für die CI hinterlegt. Den tatsächlichen Railway-Build und die Übernahme auf deiner Website nach dem Upload prüfen.
