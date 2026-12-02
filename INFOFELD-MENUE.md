# Informationen im Hauptmenü verwalten, vorne groß anzeigen

Cacheversion `notice-navigation-1`.

## Gewünschte Anordnung

Im Hauptmenü steht jetzt direkt unter **Belegprüfung** der neue Punkt **Informationen**. Auf dem Handy zuerst das Menü oben links öffnen.

- **Informationen → Info hinzufügen:** Eintrag schreiben, bei Bedarf Veranstaltungsdatum wählen und veröffentlichen.
- Hier stehen auch die Löschknöpfe – nur für den jeweiligen Verfasser bzw. die Administration.
- **Im großen Infofeld unter der oberen Kopf-/Symbolzeile stehen ausschließlich die veröffentlichten Informationen**, gut lesbar mit 20 bis 28 px großem Text. Kein „Info hinzufügen“- und kein Löschknopf im vorderen Anzeigefeld.
- Auf der Verwaltungsseite „Informationen“ wird das vordere Infofeld nicht noch einmal doppelt angezeigt.
- Die Hausverwaltung liest die Informationen weiterhin im eigenen Rechnungseingang mit, ohne Schreib- oder Löschrechte.

Die Inhalte und Rechte bleiben unverändert. Bestehende Infobeiträge werden weder verschoben noch gelöscht; nur ihre Anzeige und der Einstieg zum Schreiben ändern sich. Eigentümer-Inhaltsrechte, eigene persönliche Wirtschaftspläne, einfache Abstimmungen und die angeheftete einzeilige Kopfzeile bleiben erhalten.

## Installation ohne Terminal

1. `Hauskreis-Info-Menue-Korrektur.zip` herunterladen und entpacken.
2. Enthaltene Programmdateien im Hauptverzeichnis des bestehenden Repositories hochladen; gleichnamige Dateien ersetzen und Ordner zusammenführen, `.github` übernehmen. Nicht die ZIP-Datei selbst hochladen.
3. Deployment abwarten, abmelden, Seite neu laden und erneut anmelden. Bei alter Anzeige Browsercache der Seite leeren.
4. Als Eigentümer im Menü **Belegprüfung → direkt darunter Informationen** prüfen. Einen Eintrag veröffentlichen und anschließend die Übersicht öffnen: großer Infotext, ohne Hinzufügen-/Löschknöpfe.

Das Änderungsarchiv ist kumulativ ab der vollständigen Veröffentlichung „Startlogo & Postfach“ und umfasst auch alle später gelieferten Korrekturen. Für ältere/unklare Ausgangsstände stattdessen beide vollständigen Teile `Hauskreis-Info-Menue-Teil-1.zip` und `Teil-2.zip` dieser Veröffentlichung verwenden. Jeder Teil enthält weniger als 100 Dateien; `Gesamt.zip` ist die Alternative zu beiden Teilen.

**Bestehende Datenbank, Infobeiträge, Uploads, Konten, Stimmen, Railway-Volume und sämtliche produktiven Einstellungen behalten.** Kein neues Setup und keine neue Hausverwaltungs-/Kontofreigabe nötig. Vorher regulär sichern.

## Prüfung und Status

Der Eigentümer-Browserablauf prüft die exakte Menüposition unter Belegprüfung, Hinzufügen/Löschen nur auf der Informationsseite, die reine vordere Anzeige mit mindestens 20 px großem Text, mobile Navigation sowie die weiterhin lesende Hausverwaltung. Ansichten mit 320/390/768/1440 px ohne Seitenüberlauf, keine erfassten JavaScript-/CSP-Fehler im neuen Lauf. Alle 18 Chromium-Browserprüfungen erneut bestanden.

Backend unverändert gegenüber der letzten Veröffentlichung mit 321 bestandenen Tests in 24 Suiten. Python-/JavaScript-Syntax, Repository-/Paketabgleich und Archivintegrität geprüft; private Importadressen ausgeschlossen. Keine echten Konten oder Mailanbieter für Tests verwendet, kein Deployment oder Produktivdatenzugriff. Keine physischen Mobilgeräte oder Docker-Neubauten getestet.
