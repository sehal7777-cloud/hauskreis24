# Gemeinsame Eigentümeransicht und Informationstafel

Programm-/Cacheversion `owner-content-1`.

Diese Änderung setzt die ausdrücklich bestätigte neue Freigabe um: **gemeinsame Einsicht und fachliche Bearbeitung aller Wohnungsinhalte, ausgenommen fremde persönliche Wirtschaftspläne**. Sie ersetzt die engeren Sichtbarkeitsangaben früherer Versionsanleitungen. Eigentümerkonten bleiben technisch Eigentümerkonten; es werden keine Konten zu Administratoren umgewandelt.

## Gleiche Inhaltsansichten für Eigentümer

Alle freigeschalteten Eigentümer können:

- alle Straßen, Gebäude und Wohnungen auswählen;
- Kosten, Zahlungen, erfasste Rückstände, Jahresabrechnungswerte, Maßnahmen und sonstige Wohnungsunterlagen aller Wohnungen ansehen;
- die zugehörigen Dateien ansehen/herunterladen und zu beliebigen Wohnungen hochladen;
- Kosten-/Zahlungswerte, Jahreswerte, Maßnahmen, Kostenanteile und Vergleichswerte nach Quellenprüfung bearbeiten;
- Jahre ergänzen, PDF-Zahlen mit Vorschau/Bestätigung übernehmen, Beleg- und Rechnungsabgleiche dokumentieren;
- Namen und Jahr sichtbarer Dateien korrigieren, ohne deren Inhalt oder Hochladenden zu ersetzen;
- Kosten- und Wohnungsberichte sowie Abstimmungsergebnisberichte abrufen.

Die bestehenden fachlichen Eingabeprüfungen bleiben bestehen: Centbeträge, Jahr-/Wohnungszuordnung, Bestätigung der Zahlenübernahme, Konfliktprüfung, keine doppelte Kostenaddition. Eine Bearbeitung ist keine unabhängige Prüfung ihrer Richtigkeit.

### Wirtschaftspläne bleiben eine eigene Ausnahme

**Persönliche Wirtschaftsplan-PDFs und wohnungsbezogene persönliche Planwerte bleiben auf die eigene zugeordnete Eigentümerpartei und Administration beschränkt.** Fremde persönliche Pläne erscheinen nicht in Dokumentlisten, Dateivorschauen, Berichten oder der Zahlenprüfung. Auch direkte API-Aufrufe bleiben gesperrt; ein im Altbestand falsch als „alle“ abgelegter persönlicher Plan wird dadurch nicht allgemein sichtbar.

Wenn ein Eigentümer den Reiter **Wirtschaftsplan** öffnet, wird direkt der Uploaddialog für die eigene Wohnung angezeigt. War zuvor eine andere Wohnung ausgewählt, wechselt die Ansicht zur eigenen Wohnung. Bei mehreren eigenen Wohnungen kann im Dialog gewählt werden. Vorhandene eigene Pläne sind nach Schließen des Uploaddialogs in der eigenen Planansicht sichtbar; dort gibt es weiterhin „hochladen/ersetzen“ und das geschützte Fassungsarchiv.

Ohne eigene Wohnungszuordnung kann kein persönlicher Plan hochgeladen werden; dann erscheint ein gezielter Hinweis. Die übrigen gemeinsam freigegebenen Wohnungsdaten bleiben trotzdem nutzbar. Keine Zuordnung wird geraten. Gleiche Wohnung/gleiches Planjahr wird weiterhin erst nach zusätzlicher Bestätigung ersetzt, andere Jahrgänge bleiben erhalten. Ersetzte Fassungen werden geschützt archiviert, nicht physisch gelöscht.

Gemeinsame WEG-Gesamtwirtschaftspläne bleiben Gemeinschaftsinhalte; die Ausnahme betrifft die persönlichen Wohnungspläne.

### Löschen ist nicht gemeinsames Bearbeiten

- Eine Datei löschen dürfen **nur das tatsächlich hochladende Konto oder die Administration**. Das gilt auch in der Wohnungsdateiliste. Der Hochladende wird beim Bearbeiten nicht geändert.
- Wohnungs-/Maßnahmeninhalte, Eigentümerparteien, Konten sowie ganze Austauschthemen/Antworten können Eigentümer nicht löschen.
- Die ausdrücklich erlaubte zweite Ausnahme sind eigene Infobeiträge, siehe unten.
- Quellenbestätigungen abhängiger Daten werden beim Löschen einer Quelldatei wie bisher zur erneuten Prüfung zurückgesetzt. Dateilöschung ist keine rückwirkende Entfernung heruntergeladener Kopien oder Backups.

### Was weiter geschützt bleibt

**Zugangsschutz, Kontoanlage/-freigabe/-sperrung, Eigentümeridentität und Kontozuordnung, Rollen, formelle Stimmrechtsfreigaben, technische Verwaltungs-/Sicherheitseinstellungen sowie fremde Postfachgeheimnisse bleiben gesondert geschützt.** Auch die Vorbereitung und der zulässige Abschluss von Abstimmungen sind gemeinsame Inhaltsfunktionen. Bei formellen Verfahren bleiben die bisherigen vollständigen Verzeichnis-, Stimmkonten-, Prüfvermerk- und Fristprüfungen zwingend; die Inhaltsfreigabe überspringt diese nicht. Ein einfaches Meinungsbild verleiht keine formellen Rechte. Der Administrationsbereich wird nicht allgemein geöffnet.

Die gemeinsame Inhaltsansicht ist kein öffentlicher Zugang. Sie setzt einen freigeschalteten Eigentümerzugang voraus. Die eingeschränkte Hausverwaltung erhält keine Wohnungs-, Finanzbearbeitungs-, Chat- oder Abstimmungsrechte.

## Breites Infofeld unter der Kopfzeile

Nur auf der Übersicht/Kostenstartseite erscheint unter der oberen Symbol-/Kopfzeile das breite reine Anzeigefeld mit Informationstext und freiwilligem Termindatum. Keine Überschrift, Erklärung, Verfasser-/Erstellzeile oder Knöpfe im vorderen Feld. Auf Belegprüfung und anderen Arbeitsseiten wird es nicht angezeigt. Im Rechnungseingang der Hausverwaltung ist die Information weiterhin lesbar.

- **Eigentümer und Administration:** Unten im Hauptmenü nach **Eigentümer → Informationen → Info hinzufügen** (beim Admin vor Zugangsschutz) öffnen, Information eingeben, bei Bedarf Veranstaltungsdatum wählen und veröffentlichen. Im vorderen Infofeld stehen nur die Informationen in großer Schrift; dort sind keine Hinzufügen-/Löschknöpfe. Löschen erfolgt auf der Informationsseite.
- Bis zu 5000 Zeichen, Zeilenumbrüche werden erhalten. Nur Text, kein ausführbares HTML und keine Anhänge.
- **Lesen:** alle freigeschalteten Eigentümer und die Hausverwaltung.
- **Entfernen:** nur der Verfasser oder die Administration; vorher Bestätigung.
- Die Hausverwaltung liest mit, kann aber nicht schreiben oder entfernen.
- Verfasser und Erstellzeitpunkt sind auf der Informations-Verwaltungsseite sichtbar, nicht im vorderen Feld. Das freiwillige Termin-Datum steht auch im vorderen Feld.
- Einträge bleiben beim Seitenwechsel und nach erneuter Anmeldung erhalten; sie liegen in der bestehenden Datenbank, nicht nur im Browser. Kein E-Mail-Versand.
- Aktualisierung bei sichtbarer Seite ungefähr alle 25 Sekunden. Ältere Einträge lassen sich ab jeweils 50 Einträgen nachladen. Der Anzeigebereich scrollt, damit lange Informationen die restliche Seite nicht endlos verdrängen.

Beispiel: „Die nächste Eigentümerversammlung findet am 15. Januar um 18 Uhr im Gemeinschaftsraum statt. Bitte die Tagesordnung mitbringen.“

Bitte keine Passwörter, Einmalcodes oder unnötigen personenbezogenen Angaben veröffentlichen. Der Betreiber muss Rechtsgrundlagen, Information der Betroffenen und angemessene Lösch-/Aufbewahrungsfristen für die erweiterten Einsichtsrechte und Infobeiträge prüfen. Einträge bleiben bis zur berechtigten Löschung gespeichert; keine automatische Termin-Löschung. Die hier getroffene Freigabe ersetzt diese Prüfung nicht.

## Installation ohne Terminal

1. Reguläre Sicherung des aktuellen produktiven Datenbestands erstellen.
2. **`Hauskreis-Eigentuemer-Infofeld-Korrektur.zip`** entpacken.
3. Inhalte im Hauptverzeichnis des bestehenden Programm-Repositories hochladen, gleichnamige Programmdateien ersetzen und Ordner zusammenführen; `.github` übernehmen. Nicht die ZIP-Datei selbst hochladen.
4. Deployment abwarten. **Als Eigentümer abmelden, die Seite neu laden und erneut anmelden.** Bei alter Darstellung Browsercache der Seite leeren.
5. Fremde Wohnung unter Wohnungsspiegel öffnen: Kosten und Dateien müssen erreichbar sein. Den Wirtschaftsplan-Reiter öffnen: eigener Upload erscheint. Information veröffentlichen und mit anderem Eigentümerkonto bzw. Hausverwaltung gegenprüfen.

Das Änderungsarchiv ist kumulativ ab der vollständigen Veröffentlichung „Startlogo & Postfach“ und enthält alle danach gelieferten Korrekturen, einschließlich einfacher Abstimmungen, gemeinsamer Gebäudeauswahl, angehefteter einzeiliger Kopfzeile, persönlicher Wirtschaftspläne und CSV-Sammelfreigabe.

Bei älterem/unklarem Ausgangsstand beide vollständigen Teile **`Hauskreis-Eigentuemer-Infofeld-Teil-1.zip`** und **`Teil-2.zip`** dieser Veröffentlichung verwenden. Jeder Teil enthält weniger als 100 Dateien. `Gesamt.zip` ist die Alternative zu beiden Teilen.

**Datenbank, Stimmen, Konten, Uploads und produktive Einstellungen behalten.** Insbesondere Railway-Volume, `DATA_DIR`, `SECRET_KEY`, `PUBLIC_URL`, Mail-/OAuth-Konfiguration und Betreiberangaben nicht ersetzen. Keine erneute Hausverwaltungseinrichtung oder Kontofreigabe erforderlich. Die neue Tabelle für Infobeiträge wird beim Start ergänzend in der bestehenden Datenbank angelegt.

## Prüfungen und Status

- 321 synthetische Backendtests in 24 Suiten, davon 21 neue für gemeinsame Eigentümer-Inhaltsrechte und Infobeiträge. Frühere Tests mit engerer Sichtbarkeit wurden an die ausdrücklich geänderte Freigabe angepasst; Sicherheits-/Zugangsschutz- und Hausverwaltungssperren bleiben separat geprüft.
- 18 Chromium-Browserprüfungen, einschließlich neuem Ablauf mit echten Passwort-/OTP-Routen und simuliertem Mailtransport: fremde Wohnungskosten bearbeiten, fremde Abrechnung öffnen, Datei selbst hochladen/löschen, fremde Datei nicht löschen, eigener Plan-Upload, Infoanzeige bei anderem Eigentümer und Hausverwaltung, Verfasser-/Adminlöschung, Schutz vor ausführbarem Text.
- 320/390/768/1440 px ohne Seitenüberlauf geprüft. Mobile Infofelder für Eigentümer und Hausverwaltung visuell kontrolliert. Keine erfassten JavaScript-/CSP-Fehler im neuen Browserlauf.
- Python-/JavaScript-Syntax, Repository-/Paketabgleich, Archivintegrität sowie Ausschluss privater Importadressen geprüft.

Diese Lieferung wurde **nicht auf der laufenden Website installiert**, nicht zu GitHub hochgeladen und hat keine produktiven Daten geändert. Keine echten Konten, E-Mail-Empfänger oder Anbieter für Tests verwendet. Kein Docker-Neubau und keine physischen iOS-/Android-Geräte getestet. Betreiberprüfung, Backup/Restore-Test und unabhängige Sicherheitsprüfung vor dem produktiven Einsatz bleiben erforderlich.
