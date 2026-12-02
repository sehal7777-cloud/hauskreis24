# Hauskreis 24 – Themenchat, neue Anmeldung und Rechnungseingang

## Was dieses Update verändert

### 1. Austausch als Themenchat

- Oben neben der Glocke **Austausch** öffnen. Am Computer stehen links die Themen und rechts der gewählte Gesprächsverlauf – kein Antwort-Popup mehr.
- Auf dem Handy zunächst ein Thema auswählen. Der Zurückpfeil im Gespräch führt zur Themenliste.
- Alle freigeschalteten Eigentümer und die Eigentümer-Administration können im Thema schreiben. Die Hausverwaltung hat keinen Chat-Zugang.
- Nachrichten erscheinen als Sprechblasen mit Namen, Zeit und stabilen Teilnehmerfarben. Eigene Nachrichten stehen rechts. Die runde Papierflieger-Taste sendet; kein „Antwort veröffentlichen“.
- Am Computer sendet auch Enter; Shift+Enter fügt eine neue Zeile ein. Mobil bleibt die Sendetaste maßgeblich. Deutsche Rechtschreibprüfung, sofern auf dem Gerät aktiviert; keine ungefragte Textumschreibung und kein externer Korrekturdienst.
- Neue Themen und Nachrichten werden ungefähr alle acht Sekunden abgefragt, solange der Bereich geöffnet und die Seite sichtbar ist. Keine erfundenen Online-, Gelesen- oder Tippanzeigen.
- Aktualisierungen tauschen das Eingabefeld nicht aus. Entwürfe bleiben beim Themenwechsel innerhalb derselben Sitzung im Arbeitsspeicher. Sie werden nicht dauerhaft im Browser gespeichert und gehen beim Neuladen/Abmelden verloren.
- Verfasser können ihr eigenes Thema löschen; die Administration alle Themen. Bestätigung erforderlich, einschließlich aller Nachrichten. Die Papierkorb-Taste steht im Gesprächskopf.

### 2. Einheitliche, getrennte Anmeldeeingänge

Die Anmeldeseite hat drei gleich gestaltete Bereiche mit klarer Beschreibung und Passwort-Anzeige/Verbergen-Taste:

- **Eigentümer:** vorhandenes freigegebenes Konto; Aktivierung und persönlicher Einmalcode bleiben möglich.
- **Hausverwaltung:** bestehendes Verwaltungskonto; Passwort plus E-Mail-Code.
- **Administration:** bestehendes Administrationskonto; Passwort plus E-Mail-Code.

Direktlinks für die bestehende Website nach Bereitstellung:

- `https://www.hauskreis-24.de/?portal=owner`
- `https://www.hauskreis-24.de/?portal=management`
- `https://www.hauskreis-24.de/?portal=admin`

Die Auswahl ist **keine Rollenvergabe**. Ein Eigentümerkonto wird dadurch nicht zum Verwaltungs- oder Administrationskonto. Zugangsdaten im falschen Eingang werden abgewiesen. Bestehende Sicherheitscodes, Aktivierung, Offline-Zugang und Sitzungswiderruf bleiben erhalten. Es wurden keine echten Konten erstellt und keine Zugangsdaten oder E-Mails verschickt.

### 3. Hausverwaltung: ausschließlich PDF-Rechnungseingang

Nach der Anmeldung sieht die Hausverwaltung nur ihren Rechnungseingang, ihre Einreichungen, deren Prüfstatus und die Abmeldung.

**Erlaubt:**

- gemeinschaftliche Originalrechnungen als lesbare, unverschlüsselte PDF einreichen;
- Abrechnungsjahr angeben; Rechnungsbetrag, Aussteller und Rechnungsnummer optional erfassen;
- eigene eingereichte PDF-Rechnungen ansehen/herunterladen;
- den eigenen Prüfstatus lesen und aktualisieren.

**Nicht erlaubt – auch direkt per API gesperrt:**

- andere Dateitypen, Berichte, Angebote, persönliche Abrechnungen oder private Wohnungsunterlagen hochladen;
- fremde Dateien, Eigentümerlisten, persönliche Werte, Chats oder Abstimmungen lesen;
- Dateien löschen, Dateiangaben nachträglich verändern, Konten verwalten;
- Jahreskosten, Finanz-/Planwerte, Wohnungszuordnungen oder Prüfvermerke ändern;
- Rechnungen selbst als geprüft freigeben.

Korrekturen oder Löschungen erfolgen über die Eigentümer-Administration. Diese strengere Regel ersetzt ältere Anleitungen, die der Hausverwaltung noch Lesen allgemeiner Daten oder Löschen eigener Uploads zugestanden haben. Eigentümer behalten ihre bisherigen Rechte an eigenen Dateien.

**Verwaltungskonto ohne Terminal:** Als Administration **Zugangsschutz → Hausverwaltung hinzufügen** öffnen und Namen sowie geprüfte E-Mail-Adresse freigeben. Die Freigabe gilt sieben Tage. Die Verwaltung aktiviert danach ihren Zugang über **Hausverwaltung → Hausverwaltungszugang aktivieren**, setzt ihr eigenes Passwort und bestätigt den E-Mail-Code. Bestehende Konten werden nicht überschrieben. Genaue Schritte: `EINFACH-ERSETZEN-VERWALTUNGSZUGANG.md`. Die frühere Einrichtung über `manage.py create-management` bleibt als optionaler technischer Weg bestehen, ist aber nicht mehr erforderlich.

### 4. Dokumente → Rechnungsprüfung

Eigentümer und Administration finden unter **Dokumente** zwei klar getrennte Bereiche:

1. **Alle Dokumente:** bisherige zugängliche Unterlagen und geschützte eigene Dateien.
2. **Rechnungsprüfung:** gemeinschaftlich freigegebene Originalrechnungen mit Jahr, Aussteller, Einreichungsbetrag, Original-PDF und Prüfstand.

Die Hausverwaltung bestätigt beim Upload, dass der Gemeinschaftsbezug und die erforderlichen Schwärzungen geprüft sind. Danach ist die Rechnung für berechtigte Eigentümer sichtbar. **Es gibt keine automatische Schwärzung und keinen integrierten Virenscanner.** Die PDF-Lesbarkeitsprüfung ist weder ein Schadsoftwaretest noch ein inhaltlicher Nachweis, dass ein Dokument tatsächlich eine Rechnung ist.

**Ablauf für die Administration:**

1. Rechnung öffnen: **Mit Jahresabrechnung prüfen**.
2. Passende Kostenposition des tatsächlichen Dokumentjahres wählen.
3. **Original ansehen**, Betrag und Inhalt abgleichen; über die feste Zurück-Taste zur Prüfung zurückkehren. Eingetragene Texte und Auswahl bleiben dabei erhalten. Die Bestätigung wird bewusst nicht automatisch gesetzt.
4. Rechnungsbetrag laut tatsächlich geprüftem Original erfassen.
5. **Manuell zuordnen** oder **Klärung offen** wählen, nachvollziehbaren Prüfvermerk schreiben und den manuellen Abgleich bestätigen.
6. Prüfstand speichern. Eigentümer können den Vermerk und Verlauf lesen, aber nicht verändern. Die Hausverwaltung sieht nur Status und Zeitpunkt, nicht die internen Prüfvermerke oder gesamten Jahreszahlen.

Eine Rechnung hat jeweils eine aktive Zuordnung. Erneutes Speichern ersetzt diese Zuordnung, statt sie doppelt zu zählen. Die Übersicht **Zuordnung zu den Jahreskosten** stellt je Jahr/Kostenposition die bestätigte Jahresposition und die Summe der hier manuell zugeordneten Belege gegenüber. Mehrere Rechnungen können derselben Kostenposition zugeordnet werden. Die Aufteilung einer Rechnung auf mehrere Positionen ist hier nicht enthalten und bleibt manuell außerhalb dieser Ein-Zuordnung-Prüfung zu klären.

**Fachliche Grenzen:**

- Hochladen ist keine Zahlenbuchung. Es werden niemals Jahreskosten durch einzelne Rechnungen erhöht.
- Eine Einzelrechnung muss nicht dem gesamten Jahresbetrag entsprechen. Eine verbleibende Differenz dieses Beleg-Teilbestands ist weder ein Fehlbetrag noch ein Betrugsnachweis.
- Auch vollständige rechnerische Belegabdeckung ist kein Nachweis für Ausführung, Rechtmäßigkeit oder Bankzahlung. Es wird keine automatische Gesamtabrechnung als korrekt bescheinigt.
- Es werden nur vorhandene bestätigte Jahreskostenpositionen angeboten, einschließlich neuer bestätigter Jahre. Ohne geeignete Jahresquelle bleibt die Zuordnung gesperrt. Keine geschätzten Kategorien, Anteile oder Nullwerte.
- Quellenänderungen oder ein geändertes Dokumentjahr machen eine frühere Zuordnung erneut prüfpflichtig. Solche Zuordnungen werden nicht mehr als bestätigte Belegabdeckung gezählt.
- Die Erfassung unterstützt nichtnegative Beträge; Gutschriften/negative Korrekturen müssen gesondert fachlich behandelt werden.
- Bei Dateilöschung entfernt die Administration auch die zugehörige aktive Jahreszuordnung und den dokumentbezogenen Prüfverlauf. Das allgemeine Löschprotokoll bleibt bestehen. Bereits importierte Finanzzahlen werden dadurch nicht heimlich verändert.

## Installation auf deiner bestehenden Website

1. Datenbank und Uploads regulär sichern. Railway-Volume, DATA_DIR, Domain, Maildienst und vorhandene Geheimnisse unverändert lassen.
2. **Beide Teilarchive** entpacken. Den Inhalt von Teil 1 ins Repository-Hauptverzeichnis laden. Danach den Inhalt von Teil 2 ebenfalls dorthin laden und Ordner zusammenführen. Nicht die ZIP-Dateien selbst hochladen.
3. Auch `Dockerfile`, `invoice_portal.py`, `templates`, `static`, `scripts` und `.github` vollständig übernehmen. Der Dockerfile enthält das neue Modul ausdrücklich.
4. Erst nach erfolgreichem Build/Deployment neu laden, gegebenenfalls mit geleertem Browsercache. Die Asset-Version wurde geändert.
5. Als Administration über den Administrations-Eingang anmelden. Themenchat und Rechnungsprüfung testen. Anschließend mit einem vorhandenen Verwaltungs- und Eigentümerkonto die jeweiligen eingeschränkten Ansichten prüfen.
6. Keine Volumes löschen, keine Datenbank ersetzen und keine Wohnungsstruktur zurücksetzen. Das Update ergänzt drei Tabellen für Rechnungseingang, Zuordnung und Prüfverlauf. Bestehende Eigentümer, Dateien, Nachrichten, Finanzwerte und die neun Häuser mit 72 Wohnungen bleiben erhalten.

## Geprüfter Lieferstand

175 Tests in 15 getrennten Testsuiten sowie neun synthetische Browserprüfungen bestanden. Zusätzlich Python-/JavaScript-Syntax und Repository-Datenschutzprüfung. Mobil in Chromium emuliert, kein Test auf einem physischen iPhone. Keine echten Eigentümerdaten oder Original-PDFs im Quellcodepaket; kein echter Mailversand und keine neuen echten Zugänge.

**Die laufende Website wurde hierdurch noch nicht geändert. Das Paket muss vollständig hochgeladen und erfolgreich bereitgestellt werden.**
