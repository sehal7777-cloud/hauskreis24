# Information nur vorne anzeigen – Schreiben im unteren Hauptmenü

Cacheversion `notice-front-only-1`. Diese Anleitung ersetzt die zuvor gelieferte Anordnung unter „Belegprüfung“.

## Entsprechend den markierten Bildern korrigiert

- **Auf Belegprüfung erscheint kein Infofeld mehr.** Ebenso nicht auf Wohnungsspiegel, Dokumenten, Kostenvergleich oder Abstimmungsseiten.
- **Nur auf der Übersicht/Kostenstartseite** steht der veröffentlichte Informationstext groß im vorderen Feld unter der Kopfzeile. Ein freiwillig angegebenes Veranstaltungsdatum steht darüber.
- Im vorderen Feld gibt es **keine Überschrift „Informationen für alle“, keinen Erklärungstext, keine Verfasser-/Erstellzeile und keine Hinzufügen-/Löschknöpfe**. Es enthält ausschließlich die veröffentlichten Informationen und das freiwillige Termindatum.
- Ohne Einträge bleibt das vordere Feld ausgeblendet. Es wird kein leeres Verwaltungsfeld aufgedrängt.
- Im Hauptmenü steht **Informationen unten nach Eigentümer**, beim Admin unmittelbar vor **Zugangsschutz**. Nicht unter Belegprüfung. Auf dem Handy zuerst das Menü oben links öffnen.
- **Informationen → Info hinzufügen:** Hier kann ein Eigentümer schreiben und veröffentlichen. Nur hier gibt es auch die Löschknöpfe für Verfasser bzw. Administration.
- Die Hausverwaltung liest die Informationen weiterhin auf ihrer eigenen Rechnungseingangs-Startseite, ohne Schreib- oder Löschrechte.

Bestehende Einträge und alle bisherigen Rechte bleiben erhalten. Einträge werden nicht neu angelegt oder verschoben. Datum, Verfasser und Erstellzeitpunkt sind auf der Verwaltungsseite „Informationen“ weiterhin sichtbar, nur nicht mehr im vorderen reinen Anzeigefeld.

## Installation ohne Terminal

1. `Hauskreis-Info-Anzeige-Korrektur.zip` herunterladen und entpacken.
2. Enthaltene Programmdateien im Hauptverzeichnis des bestehenden Repositories hochladen; gleichnamige Dateien ersetzen und Ordner zusammenführen, `.github` übernehmen. Nicht die ZIP-Datei selbst hochladen.
3. Deployment abwarten, abmelden, Seite neu laden und erneut anmelden. Bei alter Anzeige Browsercache der Seite leeren.
4. Als Eigentümer **Übersicht** öffnen: nur Information und freiwilliges Datum. **Belegprüfung** öffnen: kein Infofeld. Im Hauptmenü unten **Informationen** zum Schreiben öffnen.

Das Änderungsarchiv ist kumulativ ab der vollständigen Veröffentlichung „Startlogo & Postfach“ und umfasst auch alle später gelieferten Korrekturen. Für ältere/unklare Ausgangsstände stattdessen beide vollständigen Teile `Hauskreis-Info-Anzeige-Teil-1.zip` und `Teil-2.zip` dieser Veröffentlichung verwenden. Jeder Teil enthält weniger als 100 Dateien; `Gesamt.zip` ist die Alternative zu beiden Teilen.

**Bestehende Datenbank, Infobeiträge, Uploads, Konten, Stimmen, Railway-Volume und sämtliche produktiven Einstellungen behalten.** Kein neues Setup und keine neue Hausverwaltungs-/Kontofreigabe nötig. Vorher regulär sichern.

## Prüfung und Status

Der Eigentümer-Browserablauf prüft die exakte Menüposition nach Eigentümer/vor Zugangsschutz, Hinzufügen/Löschen nur auf der Informationsseite, die reine vordere Anzeige mit mindestens 20 px großem Text, das Fehlen des Felds auf Belegprüfung/Dokumenten/Kostenvergleich/Abstimmungen/Wohnungsspiegel sowie mobile Navigation und die weiterhin lesende Hausverwaltung. Ansichten mit 320/390/768/1440 px ohne Seitenüberlauf, keine erfassten JavaScript-/CSP-Fehler im neuen Lauf. Alle 18 Chromium-Browserprüfungen erneut bestanden.

Backend unverändert gegenüber der zuletzt vollständig geprüften Veröffentlichung mit 321 bestandenen Tests in 24 Suiten. Python-/JavaScript-Syntax, Repository-/Paketabgleich und Archivintegrität geprüft; private Importadressen ausgeschlossen. Keine echten Konten oder Mailanbieter für Tests verwendet, kein Deployment oder Produktivdatenzugriff. Keine physischen Mobilgeräte oder Docker-Neubauten getestet.
