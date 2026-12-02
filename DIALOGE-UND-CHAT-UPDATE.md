# Hauskreis 24 – Dialoge, PDF-Prüfung und Austausch

## Enthalten

- PDF- und andere Dialoge haben einen feststehenden Kopf mit Schließkreuz und eine separate untere Schaltfläche „Fenster schließen“. Nur der Inhalt scrollt. Escape schließt ebenfalls; auf Mobilgeräten lässt sich der obere Griff nach unten ziehen.
- Original-PDFs und erzeugte PDF-Berichte öffnen innerhalb des geschützten Programms mit lokaler Canvas-Vorschau, nicht in einem festhängenden Browser-PDF-Fenster. Die Vorschau ist auf 30 Seiten beschränkt; vorhandene Original-Downloadlinks bleiben erhalten. Keine externen PDF-Dienste.
- Bei der Zahlenprüfung sind Quelle, Beträge und Bestätigung geordnet. Mobil erscheinen Kostenpositionen als Karten; WEG-Gesamtbeträge und persönliche Anteile bleiben getrennt. Vom Original führt „Zurück zur Zahlenprüfung“ zurück. Häkchen werden dabei aus Sicherheitsgründen neu gesetzt; ohne ausdrückliche Bestätigung kein Import.
- Hauptzahlen haben einheitliche Zeilenhöhen und tabellarische Ziffern. Auf schmaleren Geräten werden sie in zwei Spalten dargestellt.
- „Austausch“ steht oben unmittelbar neben den Benachrichtigungen. Gespräche sind durchsuchbar; Nachrichten haben Sprechblasen, Absendernamen, Zeiten und stabile Farben je Teilnehmer. Farben sind nur eine Hilfe: Namen bleiben sichtbar. Keine erfundene Anwesenheitsanzeige oder Lesebestätigung.
- Der Chat fragt ungefähr alle acht Sekunden neue Beiträge ab, solange er geöffnet und die Seite sichtbar ist. Das Eingabefeld wird dabei nicht neu aufgebaut. Entwürfe bleiben beim Schließen/erneuten Öffnen innerhalb derselben Sitzung im Arbeitsspeicher; beim Abmelden, Kontowechsel oder Neuladen gehen sie verloren. Keine lokale dauerhafte Speicherung privater Nachrichten.
- Senden mit Schaltfläche, auf Geräten mit präzisem Zeiger auch mit Enter; Shift+Enter fügt einen Absatz ein. Während einer laufenden Übertragung ist der Sendeknopf gesperrt. Nachrichtenkennungen verhindern doppelte Nachrichten beim Wiederholen nach einem Verbindungsfehler. Fehler lassen den Entwurf stehen.
- Eingabefelder unterstützen deutsche Rechtschreibprüfung des Geräts/Browsers, sofern dort aktiviert und verfügbar. Kein Cloud-Korrekturdienst; Texte werden nicht ungefragt umgeschrieben. Eine garantierte automatische Grammatikverbesserung ist nicht enthalten.
- Eigene Themen können ihre Verfasser löschen; die Administration kann alle Themen löschen. Bestätigung erforderlich; das Thema und seine Antworten werden gemeinsam entfernt. Andere Eigentümer können fremde Themen nicht löschen. Protokollierung ohne Nachrichtentexte.
- Schwarze Schaltflächen wurden durch helle Grün-/Naturtöne mit dunkler Schrift ersetzt.

## Installation auf bestehender Installation

1. Aktuelle Datenbank und Uploads regulär sichern. Railway-Volume, DATA_DIR und vorhandene Umgebungsvariablen unverändert lassen.
2. Beide Teilarchive entpacken. Den **Inhalt** von Teil 1 ins Repository-Hauptverzeichnis hochladen. Den **Inhalt** von Teil 2 ebenfalls dorthin hochladen; vorhandene Ordner zusammenführen. ZIP-Dateien nicht als ZIP ins Repository laden.
3. Auch `templates`, `static`, `scripts` und `.github` übernehmen. GitHub blendet den Punktordner eventuell aus. Beide Teile gehören zu derselben Veröffentlichung und müssen gemeinsam übernommen werden.
4. Nach erfolgreichem Build/Deployment Seite neu laden; notfalls einmal mit geleertem Browsercache.
5. Als Administration PDF-Prüfung und Austausch testen. Anschließend mit einem normalen Eigentümerkonto prüfen, dass fremde Themen nicht löschbar und fremde persönliche Akten weiterhin unzugänglich sind.

Die Datenbank ergänzt beim Start nur die optionale Nachrichtenkennung samt Index. Es werden keine bestehenden Nachrichten, Wohnungen, Eigentümer, Belege oder Finanzwerte gelöscht oder neu verteilt. Die bisherigen Finanzübersichten und die sichere Initialisierung von neun Häusern mit 72 Wohnungen sind enthalten. Kein Zurücksetzen der Hausstruktur und kein neuer Eigentümerzugang.

## Prüfung

Geprüfter Stand: 161 Tests in 14 isolierten Testsuiten und acht synthetische Browserprüfungen bestanden. Zusätzlich JavaScript-/Python-Syntax und Repository-Datenschutzprüfung bestanden. Geprüft wurden unter anderem Schließen/Scrollen/Wischen, PDF-Prüfung und Originalrückkehr, Chat-Entwürfe, stabile Eingabe beim Abfragen, Teilnehmerfarben, Senden, HTML-Escaping, Löschrechte und ausgerichtete Hauptzahlen. Keine echten Eigentümerdaten, Kennwörter oder Original-PDFs im Quellcodepaket.

**Dieses Paket allein ändert die laufende Website nicht. Es muss erst vollständig hochgeladen und erfolgreich bereitgestellt werden.**
