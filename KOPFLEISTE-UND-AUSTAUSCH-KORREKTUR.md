# Korrektur: Kopfleiste, Austausch und offenes Eigentümer-Adressbuch

Stand 01.12.2026 · Version `header-community-3` · Programmdateien, noch kein Live-Deployment.

## Ohne Terminal austauschen

**Wenn die zuletzt gelieferte Version „Startlogo & Postfach“ bereits vollständig installiert ist:** das einzelne **Hauskreis-Eine-Kopfzeile-Korrektur.zip** entpacken und dessen Inhalt in das Hauptverzeichnis des bestehenden Repositories hochladen. Gleichnamige Dateien ersetzen, Ordner zusammenführen; auch `.github` übernehmen. Dieses ZIP ist ein Änderungsupdate, keine allein lauffähige Neuinstallation. Es enthält weniger als 100 Dateien.

**Wenn der zuletzt gelieferte Stand noch nicht installiert ist oder der vorhandene Stand unklar ist:** stattdessen beide vollständigen Teile **Hauskreis-Eine-Kopfzeile-Teil-1.zip** und **Teil-2.zip** derselben Veröffentlichung verwenden. Beide entpacken, Inhalte ins Hauptverzeichnis hochladen und gleichnamige Programmdateien ersetzen. Nicht die ZIPs selbst hochladen. Das Gesamtarchiv ist eine Alternative zu beiden Teilen, falls kein Uploadlimit besteht.

Vorher regulär Datenbank und Uploadspeicher sichern. **Datenbank, Uploads, Railway-Volume, `DATA_DIR`, `SECRET_KEY`, `PUBLIC_URL` und sämtliche bestehenden Produktionsvariablen/Zugangsdaten behalten.** Keine neue Datenbank einspielen. Deployment abwarten, Seite neu laden; bei alter Darstellung Browsercache der Seite leeren. Keine Hausverwaltungs-Neueinrichtung nötig. Im Dockerfile ist das neue Modul enthalten. Tabellen, Indizes und Trigger werden beim Start additiv angelegt, keine Terminalmigration nötig.

## Alles in genau einer Kopfzeile

Menü, Seitentitel, Austausch samt grüner Zahl/Schließen, nächster Mülltermin, Rechner und Profil stehen auch auf dem Handy **in einer gemeinsamen Zeile**. Keine zweite Symbolreihe unter dem Titel. Bei sehr wenig Platz wird nur der lange Seitentitel mit Auslassungspunkten gekürzt; Menü und Aktionen bleiben erreichbar. Auf kleinen Displays ist der Kopfbereich 64 px hoch. Der Rechner klappt direkt darunter auf und ist kein zweiter dauerhaft abgesetzter Kopfbereich.

Diese Korrektur enthält auch die Änderungen des vorherigen Kopfleisten-Updates und kann darüber installiert werden.

## Gewünschte Korrekturen

### Müll

Oben erscheint **genau eine Mülltonne**, mit Farbe und Datum des **nächsten bestätigten Abfuhrtermins** für die ausgewählte Hausadresse. Nicht mehr vier verschiedene kommende Termine nebeneinander. Klick öffnet weiterhin den vollständigen amtlichen Adresskalender mit Hauswahl und Export. Der bisherige zweiwöchige Restabfallrhythmus für die Kurzansicht bleibt erhalten; die vierwöchige Alternative steht im Kalender. Keine erfundenen Folgetermine nach dem vorhandenen Kalenderzeitraum.

### Taschenrechner

Nur ein Taschenrechner in der Kopfleiste, etwas größer und mit klaren rechteckig abgerundeten Tasten. Deutliches **×** zum Schließen; Außenklick und Escape funktionieren ebenfalls. Kein anfängliches „0“ im Ergebnisfeld. Rechentasten fokussieren nicht automatisch das Eingabefeld und lösen dadurch keine zusätzliche Gerätetastatur aus. Wer ausdrücklich ins Feld tippt, kann weiterhin manuell eingeben. Kein zweiter Rechner unten auf der Seite.

### Austausch schließen

Erneuter Klick auf das Austausch-Symbol, das zusätzliche **×**, ein Klick auf eine freie Stelle bzw. den Titel in der Kopfleiste oder **Escape** schließt den Austausch und führt zur vorherigen Ansicht zurück. Rechner, Müllkalender und andere Bedienelemente bleiben gezielt bedienbar; deren Klick zählt nicht als freier Außenbereich. Offene Dialoge und Rechner haben bei Escape Vorrang.

Ein Textentwurf im gewählten Thema bleibt beim Schließen erhalten. Eine ungesendete Sprachaufnahme wird beim Verlassen wie bisher beendet und verworfen; das Mikrofon wird freigegeben.

### Grüne Zahl

Am Austausch-Symbol steht die Zahl **ungelesener fremder Beiträge**. Eigene Beiträge zählen nicht. Gelesen wird nur die tatsächlich geladene Unterhaltung im sichtbaren Browserfenster nahe dem Nachrichtenende; das Öffnen der Themenliste allein löscht nicht sämtliche Hinweise.

Lesestände werden pro Konto und Thema gespeichert, bleiben nach erneuter Anmeldung erhalten und werden beim Entfernen des Kontos bzw. Themas bereinigt. Neue Themen und Sprachbeiträge zählen ebenfalls. Die Zahl wird bei geöffneter App regelmäßig, ungefähr alle zehn Sekunden, aktualisiert. Sie ist keine Tippanzeige oder Online-Präsenzmeldung. Ohne bisherige Lesestände können beim ersten Einsatz auch ältere fremde Beiträge als ungelesen zählen.

### E-Mail für den geschlossenen Eigentümerkreis

Das gemeinsame Adressbuch ist **für alle freigeschalteten Eigentümerkonten und die Administration geöffnet**, ohne gesonderten Sichtbarkeitsschalter. Eine alte „aus“-Einstellung blockiert es nicht mehr. Gäste und die weiterhin streng eingeschränkte Hausverwaltung erhalten keinen Zugang.

Alle Eigentümer können Empfänger auswählen und über ihr eigenes verbundenes Postfach schreiben, nicht nur die Administration. Zentrale Adresskorrekturen bleiben administrativ. Bereits importierte Adressen bleiben erhalten. Die private CSV muss nur dann noch über Zugangsschutz importiert werden, wenn dies zuvor noch nicht geschehen ist; sie gehört nicht ins Repository. Kontaktadressen erzeugen weder Konten noch Stimmen oder neue Anmeldungen.

Das Update kann keine Anbieterzustimmung ersetzen: Gmail/Hotmail brauchen weiterhin die einmalige Betreiber-Appregistrierung, jeder Benutzer verbindet sein eigenes Konto; WEB.DE nutzt ein persönliches App-Passwort. Danach gilt Empfängerauswahl → Schreiben/Anhänge → Vorschau → bewusste Versandbestätigung. Ein offenes Adressbuch bedeutet nicht, dass private Postfächer ohne Anmeldung genutzt werden können. Genaue Schritte: [STARTLOGO-UND-EIGENES-POSTFACH.md](STARTLOGO-UND-EIGENES-POSTFACH.md).

## Geprüft und Grenzen

- **243 synthetische Backendtests in 19 Suiten bestanden**, davon acht neue Tests für benutzerspezifische Lesestände, fehlende/zu große Cursor, neu eintreffende Nachrichten nach einem angezeigten Snapshot, gelöschte Themen/ID-Wiederverwendung sowie Gäste-/Verwaltungs-/CSRF-Sperren.
- **13 Chromium-Browserprüfungen bestanden**. Neue Prüfung: ein Müllsymbol/nächster Termin, einzelner größerer Rechner und seine Schließwege, keine automatische Eingabefokussierung beim Rechnen, Austausch-Rückkehr/Entwurfserhalt, grüne Zahl und deren Lesen, offenes Adressbuch ohne Schalter; Breiten 320/390/768/1440 px. Zusätzlich gemeinsame vertikale Mitte und überschneidungsfreie Anordnung von Titel und Symbolen in einer einzigen Zeile bei diesen Breiten geprüft, mit und ohne geöffneten Austausch. Vorherige Sprachaufnahme-, Dokument-, Finanz- und Verwaltungsprüfungen ebenfalls bestanden.
- Python-/JavaScript-Syntax und abschließender Repository-Scan geprüft; private Daten nicht Bestandteil der Programmarchive.

**Nicht live installiert. Keine produktiven Konten, Verbindungen, Nachrichten oder Freigaben ausgelöst.** Anbieteraufrufe bleiben simuliert; keine echten Gmail-/Microsoft-/WEB.DE-Zugänge und keine physische Mobilgerätetastatur geprüft. Die Browserprüfung bestätigt, dass Rechentasten das Eingabefeld nicht fokussieren. Kein Docker-Neubau in dieser Umgebung; CI-Buildtest bleibt enthalten. Datenverschlüsselung und Anhänge sind weiterhin weder Ende-zu-Ende-Verschlüsselung noch Virenscanner.
