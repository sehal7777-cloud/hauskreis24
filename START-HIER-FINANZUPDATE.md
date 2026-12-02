# Aktueller Hauskreis-Stand: Finanzstartseite, vollständige Gesamtzahlen, kompakte Handyansicht

## Der gefundene Fehler

Im bisherigen Dockerfile wurde aus `freigegebene_daten` nur die Hausstruktur in das Image kopiert. Die bereits bereinigten WEG-Gesamtkosten und Maßnahmenlisten waren damit im Railway-Image nicht enthalten. Die bisherigen Leser suchten außerdem nur im beschreibbaren Datenverzeichnis. Dateien hochzuladen füllte diese Gesamtauswertung nicht automatisch.

Jetzt werden alle drei ausdrücklich freigegebenen, bereinigten JSON-Quellen mit dem Image ausgeliefert. Sind die entsprechenden Finanzdateien im bestehenden Datenverzeichnis nicht vorhanden, liest die App die mitgelieferten Gesamtzahlen. Eine vorhandene eigene `weg_general.json` beziehungsweise `maintenance_archive.json` hat weiterhin Vorrang und wird nicht überschrieben.

**Es wird keine produktive Datenbank mitgeliefert, ersetzt oder geleert.** Namen, E-Mail-Adressen, persönliche Beträge und Original-PDFs sind nicht im GitHub-Paket enthalten. Die früher freigegebenen anonymisierten Gesamtkosten sind hingegen ausdrücklich Bestandteil des Pakets.

## Was vorne sichtbar ist

Nach der Anmeldung beziehungsweise unter **Übersicht** oder **WEG-Gesamtübersicht**:

- Abrechnung 2024 und 2025, mit Jahrwahl.
- Abrechnungssumme, Kosten ohne Netto-Rücklage, Reparaturkonto und Heiz-/Wasserkosten.
- Wirtschaftspläne 2026 und 2027 getrennt von Ist-Werten.
- Echte X-/Y-Jahresgrafik und Säulengrafik der größten Kostenpositionen.
- Alle Kostenpositionen in einem aufklappbaren Abschnitt.
- Reparaturbuchungen mit Zweck, Datum und Betrag; sämtliche Archivdetails über „Alle Buchungen öffnen“.
- Weiterhin vollständiger interaktiver Kostenvergleich, Quellendetails, bereinigte Berichte und Belegprüfung.
- Admin: vorhandene PDFs ohne bestätigte Übernahme direkt vorne erreichbar.
- Gemeinschaftsrechnungen, die bereits ausdrücklich als gemeinsame Rechnungen hochgeladen wurden, als Originaldatei verlinkt. Andere zugängliche Unterlagen bleiben unter Dokumente erreichbar.

Bestätigte WEG-Bereichswerte haben in der neuen Finanzübersicht Vorrang vor den Archivbeträgen. Persönliche Wohnungswerte werden dort nicht verwendet. Archivbuchungen, Quellendetails und deren Berichte bleiben ihr eigener dokumentierter Quellstand; eine neue Jahressumme erzeugt keine fehlende Einzelliste. Fehlende Einzelangaben werden nicht als Null erfunden.

## Neuer Upload-Ablauf

### Administrator lädt eine PDF hoch

1. Datei, Bereich, Kategorie und Freigabe wie bisher wählen.
2. Nach erfolgreicher Ablage startet automatisch die PDF-Zahlenprüfung; kein gesondertes Suchen unter Dokumente nötig.
3. Unterstützte Hausgeldabrechnung oder Wirtschaftsplan: Jahr, WEG-Gesamtspalte und privaten Anteil am Original prüfen. Zielbereiche bewusst wählen und bestätigen.
4. Danach öffnet sich die Finanzübersicht mit der passenden Datenart und dem erkannten Jahr. Bestätigte WEG-Zahlen sind dort sichtbar, persönliche Ist-Kennzahlen zusätzlich im Wohnungsspiegel.

### Andere Konten oder nicht unterstützte Dateien

Eigentümer und Hausverwaltung können weiterhin nach ihren Rechten hochladen. Die zentrale Zahlenübernahme und Freigabe bleibt Aufgabe des Administrators. Neue PDFs sind dort in der offenen Prüfung erreichbar.

Nicht jede PDF ist eine Jahresabrechnung: Scans, fremde Vorlagen, Einzelrechnungen, Energie-Unterabrechnungen und Reparatur-Kontolisten werden nicht blind zu Jahreskosten zusammengerechnet. Bei unklaren Beträgen bleibt die Datei erhalten, ohne erfundene Werte. Für Originalrechnungen führt ein Knopf zur Belegprüfung; dort ist die passende Buchung zuzuordnen.

Das ist notwendig, damit bereits in der Abrechnung enthaltene Rechnungen nicht ein zweites Mal als zusätzliche Kosten auftauchen. Der Upload allein ist kein Nachweis von Leistung oder Zahlung und veröffentlicht keine persönlichen Originale.

## Handy: bewusst wieder kompakter

Kleinere Abstände, normale lesbare Schrift, weniger große Karten und Schaltflächen, kompakte Anmeldung mit Logo und aufklappbare Details. Eingabefelder bleiben bei 16px, damit iPhones beim Antippen nicht ungewollt stark hineinzoomen. Exporttasten passen weiterhin in den Bildschirm; Diagrammzoom und Größenregler bleiben erhalten.

## Vollständigen Stand bei GitHub ersetzen

Vor Wartung Datenbank und Uploads privat und wiederherstellbar sichern. Das bestehende Repository und Railway-Volume weiterverwenden.

### Variante A: zwei kleine Uploadpakete

1. Die **neu bereitgestellten** `Hauskreis-GitHub-Teil-1.zip` und `Hauskreis-GitHub-Teil-2.zip` herunterladen; nicht ältere gleichnamige Downloads verwenden.
2. Beide ZIPs entpacken.
3. Auf GitHub das **Hauptverzeichnis des bestehenden Repositorys** öffnen. **Add file → Upload files** wählen und die entpackten Dateien aus Teil 1 hineinziehen. Committen.
4. Danach wieder im Hauptverzeichnis den entpackten Inhalt aus Teil 2 **einschließlich aller Unterordner** hineinziehen und committen. Die Ordner `static`, `templates`, `freigegebene_daten` usw. müssen ihre Struktur behalten.
5. Warten, bis Railway den **letzten Commit mit beiden Teilen neu gebaut und erfolgreich deployt** hat. Nicht nur das alte Image neu starten: Insbesondere das Dockerfile und die mitgelieferten Daten müssen im neuen Build enthalten sein.

### Variante B: ein vollständiges ZIP

`Hauskreis-GitHub-ready.zip` entpacken, den Ordner `hauskreis-24` öffnen und dessen Inhalt einschließlich aller Unterordner ins Repository-Hauptverzeichnis übernehmen. Nicht den äußeren Ordner zusätzlich verschachteln. Die Zweiteilung oben ist nur für den bequemeren Browserupload gedacht; beide Varianten enthalten denselben Stand.

**ZIP-Dateien selbst nicht als Programmcode hochladen.** Eine private Eigentümer-CSV gehört weiterhin ausschließlich in den geschützten Website-Import, niemals zu GitHub.

### Unverändert lassen

- Railway-Volume und `DATA_DIR=/data`.
- Bestehende Datenbank, Uploadordner und vorhandene Konten.
- Deinen bisherigen `SECRET_KEY`, Domain und funktionierende Resend-Einstellungen.
- Keine privaten Dateien oder Datenbank in den Code kopieren. Nichts unter `/data` löschen. Kein neues Volume anlegen.

Dieses Paket enthält alle bisherigen Korrekturen; alte Updatepakete müssen nicht zusätzlich eingespielt werden.

## Kontrolle nach dem Deploy

1. Website-Tab neu laden, gegebenenfalls schließen und wieder öffnen. Als Administrator anmelden.
2. **Übersicht**: 2025 auswählen. Die zuvor ausgewerteten Kostenblöcke betragen 363.837,24 EUR, die Abrechnungssumme inkl. Netto-Rücklage 371.731,26 EUR.
3. 2024 wählen: Kostenblöcke 455.592,58 EUR, Abrechnungssumme 340.834,20 EUR. Unter Reparaturen sind 46 bereinigte Kontobuchungen des Kontos 47500 verfügbar; für 2025 sind es 48. Das Reparaturkonto umfasst nicht sämtliche Rücklagenmaßnahmen.
4. Planung wählen: Gesamtplan 2026 357.063,84 EUR, 2027 396.293,20 EUR. Planung ist keine tatsächliche Ausgabe.
5. Stimmen diese Werte wegen neuer bestätigter Bereichswerte nicht überein, die im Vergleich hinterlegte Quelle prüfen – nicht einfach alte Beträge darüber importieren.
6. Bestehende PDFs vorne prüfen oder eine unterstützte neue Test-PDF hochladen: Nach der Ablage muss direkt die Prüfung erscheinen. Vorhandene echte Dokumente nicht erneut hochladen; die Dublettensperre bleibt aktiv.

Originalrechnungen werden nicht aus Kontolisten erzeugt und nicht ins öffentliche Codepaket gelegt. Sind Originale nicht auf dem Server vorhanden, zeigt die App das ausdrücklich. Fehlende persönliche Daten und Eigentümerkontakte werden durch ein Codeupdate nicht aus dem Nichts erzeugt.

## Prüfergebnis

143 automatisierte Tests in zwölf isolierten Suiten sowie sechs synthetische Browserchecks bestanden. Geprüft wurden unter anderem: leerer Datenordner mit vollständigen mitgelieferten Gesamtzahlen, Vorrang vorhandener eigener Dateien, geschützter Zugriff, Archive und Berichte, neue Finanzstartseite, direkte Uploadprüfung, bestätigte Beträge auf der Startseite, Dublettenschutz, privater Kontaktimport, Admin-OTP und mobile Größen.

Tests mit lokalen synthetischen Uploads und Chromium-Touchemulation; kein physisches iPhone und kein Safari-Test hier. Docker ist lokal nicht installiert; der tatsächliche Railway-Build muss nach deinem Upload geprüft werden. Von uns wurde weder auf GitHub/Railway hochgeladen noch die Live-Datenbank verändert oder eine echte E-Mail versendet.
