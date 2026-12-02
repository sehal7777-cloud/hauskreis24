# Kopfzeile bleibt beim Scrollen oben sichtbar

Stand 01.12.2026 · Asset-Version `sticky-header-1`.

Die bisherige einzelne Kopfzeile ist jetzt angeheftet (`position: sticky`, oben 0). Menü, Seitentitel, Austausch mit grüner Zahl/Schließen, nächster Mülltermin, Rechner und Profil bleiben beim Herunterscrollen erreichbar. Keine zweite Kopfzeile und kein Platzhalter, der den Inhalt beim Scrollen springen lässt.

Die Kopfzeile hat einen undurchsichtigen Hintergrund und bleibt über dem Seiteninhalt. Mobiles Seitenmenü, dessen Hintergrund und Dialoge liegen weiterhin darüber. Der Rechner lässt sich auch nach dem Scrollen öffnen und schließen. Auf Mobilgeräten bleibt die Zeile 64 px hoch. Für angesprungene Seitenelemente ist ein oberer Scrollabstand berücksichtigt.

## Ohne Terminal austauschen

**Für den zuletzt gelieferten vollständigen Stand „Startlogo & Postfach“ oder einen neueren Stand:** `Hauskreis-Feste-Kopfzeile-Korrektur.zip` entpacken und Inhalte im Hauptverzeichnis des bestehenden Repositories hochladen. Gleichnamige Programmdateien ersetzen, Ordner zusammenführen, `.github` übernehmen. Das kumulative Änderungsupdate enthält auch die letzten Wirtschaftsplan-, CSV- und einzeiligen Kopfleistenkorrekturen. Nicht die ZIP-Datei selbst hochladen.

Bei unklarem/älterem Ausgangsstand stattdessen beide vollständigen Teile `Hauskreis-Feste-Kopfzeile-Teil-1.zip` und `Teil-2.zip` dieser Veröffentlichung verwenden. Das Gesamtarchiv ist eine Alternative zu beiden Teilen.

Vorher regulär sichern. **Datenbank, Uploads, Railway-Volume, `DATA_DIR`, `SECRET_KEY`, `PUBLIC_URL` und alle bestehenden Produktions-/Mail-Einstellungen behalten.** Keine Datenbank ersetzen oder neu initialisieren. Keine erneute Hausverwaltungseinrichtung erforderlich. Deployment abwarten und die Seite neu laden; bei alter Darstellung Browsercache der Seite leeren.

## Prüfung und Status

Die Kopfzeile wurde bei **320, 390, 768 und 1440 px** nach dem Herunterscrollen geprüft: obere Kante bleibt am sichtbaren Fensterrand, Austausch/Müll/Rechner bleiben sichtbar und der Rechner bedienbar. Einzeilige Anordnung und bisherige Schließwege bleiben erhalten. **Alle 15 Chromium-Browserprüfungen erneut bestanden**, keine im Kopfleistenlauf erfassten JavaScript-/CSP-Fehler.

Der Backendcode ist gegenüber der letzten Veröffentlichung unverändert; dessen letzte vollständige Prüfung umfasste 280 Tests in 21 Suiten. Kein erneuter produktiver Import, kein Mailversand und kein Deployment. Keine physischen iOS-/Android-Geräte oder Docker-Neubauten in dieser Umgebung. Paket-/Repositoryabgleich schließt die private Importliste aus.
