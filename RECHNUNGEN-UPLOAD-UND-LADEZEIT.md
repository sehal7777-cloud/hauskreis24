# Weitere Gesamtabrechnungen hochladen und vergleichen – Ladefix

Programmstand `upload-performance-1`. Kumulative Austauschfassung, einschließlich der bisherigen Admin-Mailrechte und zentralen Anbieter-Einrichtung. Nicht automatisch auf der produktiven Website installiert.

## Was berichtigt wurde

1. **Bereits registrierte Alt-PDFs nicht bei jedem Nachladen neu einlesen:** Wenn ein lokales privates Übergabemanifest vorhanden war, wurden alle dort aufgeführten Original-PDFs auch nach erfolgtem Import bei jedem Admin-Nachladen erneut vollständig gelesen und gehasht. Jetzt wird zuerst geprüft, ob das Dokument schon registriert oder ausdrücklich entfernt ist. Nur noch nicht registrierte Quellen werden vor ihrer Übernahme inhaltlich überprüft. Das ist keine Abschaltung der Prüfung neu zu importierender Dateien.
2. **Keine unnötige Schreibsperre bei fertiger Hausstruktur:** Die Admin-Strukturprüfung startete bei jedem Gesamt-Nachladen eine sofortige SQLite-Schreibtransaktion, auch wenn nichts zu ergänzen war. Eine fertige oder widersprüchliche Struktur wird jetzt nur gelesen. Wenn eine belegte Ergänzung erforderlich ist, wird die Schreibsperre gezielt erworben und die Struktur darunter erneut geprüft. Konten, Wohnungszuordnungen und Beträge werden nicht neu angelegt oder umgedeutet.
3. **Schnellerer Start bei vorhandenem Dokumentindex:** Bereits mit Inhaltsfingerabdruck registrierte Dokumente werden beim Programmstart nicht nochmals vollständig gehasht. Für noch nicht indexierte Altdateien bleibt die Indexierung erhalten. Ein Datenbankindex beschleunigt die Suche nach gespeicherten Dokumentpfaden.
4. **Weniger Arbeit beim Nachladen:** Sichtbare Dokument-IDs werden einmal als Menge bereitgestellt statt für jeden Importstatus erneut die ganze Dokumentliste zu durchsuchen. Die freigegebenen Gesamtzahlen werden innerhalb des Gesamt-Nachladens nur einmal geladen. Das Lesen des hochgeladenen Inhalts für den Fingerabdruck erfolgt vor der SQLite-Schreibsperre; Rechte, Metadaten und Dubletten werden weiterhin innerhalb der Transaktion geprüft.
5. **Kein unbegrenztes Warten auf API-Antworten:** Normale API-Anfragen einschließlich Antwortinhalt haben 45 Sekunden Wartezeit im Browser; Datei-Uploads 90 Sekunden. Bereits vorhandene kürzere Abbruchgrenzen, insbesondere bei WEB.DE, bleiben wirksam. Das ist eine Browser-Wartegrenze, kein Beweis, dass ein Servervorgang abgebrochen oder nicht gespeichert wurde.
6. **Gespeichert ist nicht fehlgeschlagen:** Wenn eine Rechnung bzw. bestätigte Zahlen bereits gespeichert wurden, aber das anschließende Nachladen fehlschlägt, wird dies getrennt gemeldet. Nach gespeichertem Upload kann die Zahlenprüfung trotzdem geöffnet werden. Keine automatische Wiederholung unklarer Schreib- oder Versandvorgänge. Doppelte aktive Upload-Formularübermittlungen und gleichzeitige Klicks auf denselben Prüfknopf werden abgefangen.

Die Original-PDF bleibt eine Datei; Vergleichswerte werden erst nach Prüfung und ausdrücklicher Bestätigung übernommen. Unterschiedliche Abrechnungsjahre bleiben getrennt. Ein weiterer Beleg desselben Jahres mit abweichenden Gesamtwerten erfordert weiterhin die bewusste Ersetzungsbestätigung. Keine automatische Addition weiterer Gesamtrechnungen zu bereits erfassten Jahressummen.

## So einspielen – ohne Terminal und ohne neue Einrichtung

1. Bestehende Datenbank und Uploads regulär sichern. **Nicht löschen oder zurücksetzen.**
2. `Hauskreis-Rechnungen-Ladefix-Korrektur.zip` vollständig entpacken.
3. Die enthaltenen Dateien im Hauptordner des vorhandenen Projekt-Repositorys ersetzen bzw. ergänzen. Unterordner zusammenführen. Nicht die ZIP selbst oder einen zusätzlichen umschließenden Ordner hochladen. Bestehende Ordner nicht vorher entfernen.
4. Alle Änderungen zusammen speichern/committen und pushen. Das vorhandene Deployment vollständig abwarten.
5. Danach abmelden, die Seite vollständig neu laden und neu anmelden. Bei einem Computer nötigenfalls Strg+Umschalt+R verwenden. Im Browser müssen die neuen Dateien mit Versionskennung `upload-performance-1` geladen sein.

Die Korrektur ist kumulativ gegenüber der früheren vollständigen Portalmail-Fassung `owner-portal-mail-1`. Zwischenkorrekturen und die Mail-Einrichtung sind enthalten; nicht einzeln davor einspielen. Bei älterem oder unklarem Ausgangsstand `Hauskreis-Rechnungen-Ladefix-Gesamt.zip` oder alle drei Teile derselben Veröffentlichung verwenden. Teile nicht mit früheren Versionen mischen.

**Unverändert lassen:** Datenbank, Uploadordner, Konten, Freigaben, gespeicherte Rechnungen, Vergleichswerte, Pläne, Abstimmungen, Nachrichten, private Postfachverbindungen, Railway-Volume, DATA_DIR, SECRET_KEY, PUBLIC_URL und produktive Mail-/Anbieterkonfiguration. Keine neue Verwaltungseinrichtung, keine erneute Registrierung, kein Terminal nötig. Die Schemaänderung ergänzt nur einen Suchindex auf bestehende Dokumentpfade.

## Weitere Gesamtrechnungen prüfen

1. Zuerst unter **Dokumente** bzw. den offenen PDF-Prüfungen nachsehen, ob die vorherige Datei bereits vorhanden ist. Bei unklarer Bestätigung nicht sofort nochmals hochladen.
2. Die nächste Gesamtabrechnung als PDF hochladen und die passende Dateifreigabe bewusst wählen. Personenbezogene Originale nicht ungeprüft für die Gemeinschaft freigeben.
3. Nach erfolgreichem Upload öffnet sich bei einer Nicht-Rechnungsbeleg-Kategorie die Zahlenprüfung. Original, Jahr, Datenart, Gesamtspalte und Zuordnung kontrollieren. Eine gewöhnliche Einzelrechnung wird nicht als zusätzliche Jahresgesamtsumme addiert.
4. Gewünschten Zielbereich auswählen und bestätigen. Bei abweichenden Werten desselben Jahres nur nach Prüfung **Ersetzen** bestätigen. Andere Jahre bleiben erhalten.
5. **Alle Jahre vergleichen** öffnen; Jahr, Kennzahl und **Abrechnung / Ist** bzw. **Wirtschaftsplan** kontrollieren. Fehlende Beträge bleiben fehlend und werden nicht zu Null.

Es bleibt bei einer Datei pro Upload. Bereits gespeicherte PDFs müssen nicht nochmals hochgeladen werden: **Vorhandene PDF-Zahlen prüfen und übernehmen** nutzen. Exakt doppelte Inhalte werden weiterhin abgewiesen. Der vorhandene Parser unterstützt textbasierte Hausgeldabrechnungen und Wirtschaftspläne im unterstützten Layout; dieses Update ergänzt keine OCR und keine beliebige Erkennung jedes Rechnungslayouts. Ein unbekanntes Layout darf keine geratenen Finanzwerte erzeugen.

## Wenn die Website danach trotzdem hängt

Die öffentliche Anmeldeseite ließ sich während der Untersuchung abrufen. Das bestätigt weder die angemeldete App noch Uploads auf dem Produktivserver. Die festgestellten Code-Bremsen sind reale unnötige Arbeit; ohne Live-Protokolle ist nicht belegt, dass sie allein die gemeldete Störung verursacht haben.

Falls die Störung mit dem neuen Deployment weiter besteht, bitte senden:

- genauen Fehlertext oder Screenshot, Uhrzeit und betroffenen Bereich;
- ob bereits die Anmeldung/Übersicht hängt oder erst nach dem Upload;
- PDF-Dateigröße und Seitenzahl;
- bei unbekanntem Layout eine datenschutzgerecht geschwärzte Beispieldatei, falls deren Weitergabe erlaubt ist;
- gegebenenfalls den passenden kurzen Fehlerausschnitt aus dem Hosting-Protokoll, ohne Passwörter, Tokens, private Namen oder andere Zugangsdaten.

Bei Hosting-Meldungen zu Speichermangel, Prozessabbruch, Datenbanksperre oder Zeitüberschreitung muss die konkrete Hostingursache geprüft werden. Mehrfachklicken oder blindes Wiederholen von Uploads behebt das nicht. Keine produktive Datenbank zur Fehlerbehebung löschen.

## Prüfungen und Grenzen

**370 Backendtests in 26 Suiten sowie 19 Chromium-Browserabläufe bestanden.** Der erweiterte Finanzablauf wurde anschließend nochmals separat ausgeführt. Mehrere synthetische Gesamtabrechnungen für unterschiedliche Jahre wurden nacheinander tatsächlich über die Test-App hochgeladen, lokal ausgewertet, ausdrücklich bestätigt und im Jahresvergleich geprüft. Auch ein fehlgeschlagenes Nachladen nach erfolgreichem Upload wurde simuliert: Die Datei blieb gespeichert und die Prüfung war erreichbar. Neue Tests prüfen Parser-Timeout mit anschließend wieder möglicher Auswertung, ausgelasteten Parser ohne blockierten State, nicht erneut gelesene registrierte Manifest-PDFs, weiterhin geprüfte neue Quellen, übersprungene bereits indexierte Dateien beim Neustart und Schreibsperren nur bei nötiger Strukturergänzung. Browser-Wartegrenzen wurden mit virtueller Uhr geprüft, auch bei hängendem Antwortinhalt.

Keine echten Rechnungen oder produktiven Daten verändert, keine echten Nachrichten verschickt, keine privaten Anbieterdaten verwendet. Keine Live-Installation, kein Zugriff auf Hosting-Protokolle, kein Docker-Neubau und kein Test auf physischen Mobilgeräten. Kein quantifizierter Geschwindigkeits- oder Verfügbarkeitsnachweis für das produktive Hosting.
