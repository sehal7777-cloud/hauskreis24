# Abstimmungen aufräumen – nur Administration

Programmstand `admin-poll-delete-1`. Diese Anleitung ergänzt die Eigentümer-Bedienanleitung. Kein bereits ausgeführtes Live-Deployment.

## Als Admin löschen

1. Mit dem eigenen Administratorkonto anmelden.
2. **Abstimmungen** öffnen und bei der gewünschten Abstimmung die Detailansicht öffnen.
3. **Abstimmung löschen** wählen.
4. Den eingeblendeten Hinweis lesen und einen Löschgrund mit 5 bis 1000 Zeichen angeben.
5. **Ich möchte diese Abstimmung für alle entfernen** bestätigen und **Jetzt löschen** drücken.

Das funktioniert auch für von Eigentümern angelegte, laufende, bereits beendete oder formelle Abstimmungen, mit oder ohne abgegebene Stimmen. Eigentümer und Hausverwaltung erhalten keine Löschrechte. Die Möglichkeit der Eigentümer, neue einfache Meinungsbilder zu starten, wird durch dieses Update nicht eingeschränkt.

## Was „Löschen“ hier bedeutet

Die Abstimmung verschwindet aus allen normalen Listen, Such-/Statusansichten und Zählern. Weitere Stimmen und ein nachträglicher Abschluss sind über die App gesperrt. Auch direkte Aufrufe dieser Aktionen werden abgewiesen. Der bisherige Teilnehmerkreis, die Frage, Frist und schon abgegebene Stimmen werden nicht überschrieben oder physisch vernichtet.

Unter **Abstimmungen → Gelöschte Abstimmungen · Adminarchiv** kann nur die Administration den Löschzeitpunkt, das löschende Konto und den Grund einsehen sowie einen als **GELÖSCHT / ZURÜCKGEZOGEN – ADMINARCHIV** markierten historischen Bericht abrufen. Normale Eigentümerkonten erhalten keinen Zugriff auf Gesamtberichte gelöschter Verfahren. Bereits gespeicherte eigene Stimmerklärungen bleiben für die jeweilige abstimmende Person über den bisherigen Nachweislink abrufbar. Heruntergeladene oder versandte Kopien werden durch die Portalentfernung nicht zurückgeholt.

Eine entfernte formelle Abstimmung gilt technisch nicht mehr als laufend. Der historische Verfahrensstatus bleibt im Datensatz erhalten. Die Entfernung stellt weder den Ablauf der ursprünglichen Frist fest noch ein positives Ergebnis und **hebt keinen rechtswirksamen Beschluss auf**. Erforderliche Beschluss-Sammlungen, Protokolle, rechtliche Aufbewahrung und ein sachgerechtes Datenschutz-/Löschkonzept bleiben Aufgabe des Betreibers. Kein automatischer Versand an Teilnehmer, kein automatisches endgültiges Löschen und keine Wiederherstellungsfunktion in dieser Fassung. Datenbankänderungen von Hand sind nicht erforderlich.

## Installation ohne Terminal

### Wenn die letzte vollständige Info-Anzeige-Fassung bereits installiert ist

**Hauskreis-Admin-Abstimmungen-Kleinupdate.zip** entpacken und die enthaltenen Programmdateien und Ordner im bestehenden Repository zusammenführen. Gleichnamige Dateien ersetzen. Das Kleinupdate setzt den zuvor gelieferten Stand `notice-front-only-1` voraus, enthält aber keine privaten Daten oder Zugangsdaten.

### Falls die zuletzt installierte Fassung unklar ist

**Hauskreis-Admin-Abstimmungen-Korrektur.zip** ist das kumulative Änderungsarchiv ab der vollständigen Veröffentlichung „Startlogo & Postfach“ und enthält auch alle späteren Inhalts-, Kopfzeilen-, Infofeld- und Abstimmungskorrekturen.

Bei noch älterer Ausgangsversion beide vollständigen Teile **Hauskreis-Admin-Abstimmungen-Teil-1.zip** und **Teil-2.zip** verwenden. Jeder Teil enthält weniger als 100 Dateien; Gesamt.zip ist die Alternative zu beiden Teilen. Nicht mehrere Paketvarianten mischen.

1. Vorher Datenbank und Uploads regulär sichern.
2. ZIP lokal vollständig entpacken. Den Inhalt, nicht den umschließenden Ordner oder die ZIP selbst, in den bestehenden Repository-Hauptordner kopieren. Unterordner zusammenführen.
3. Über den gewohnten GitHub-/GitHub-Desktop-Ablauf speichern und übertragen. Deployment des neuesten Commits abwarten.
4. Abmelden, Seite neu laden und als Admin erneut anmelden. „Abstimmungen“ öffnen und den neuen Löschknopf sowie das Adminarchiv prüfen.

**Bestehende Konten, Eigentümerzuordnungen, Datenbank, Stimmen, Uploads, Infobeiträge, Railway-Volume und alle produktiven Einstellungen behalten.** Keine neue Einrichtung. DATA_DIR, SECRET_KEY, Mail-/Anbieterkonfiguration nicht verändern. Die Löschmerkmale werden beim App-Start additiv ergänzt; vorherige Abstimmungen bleiben unverändert sichtbar.

## Nachweise

- 329 Backendtests in 24 Suiten bestanden, darunter 8 neue Tests für Adminlöschung und Archiv: Fremdersteller, vorhandene Stimmen, laufende/beendete/formelle Verfahren, Rollen-/CSRF-Schutz, strikte Bestätigung und Grundlänge, wiederholte Anfragen, Vorschausperre, Migrationswiederholung, gesperrte Folgeaktionen und erhaltene persönliche Nachweise.
- Alle 18 Chromium-Browserprüfungen erneut bestanden. Löschung einer von Eigentümern beantworteten und abgeschlossenen Abstimmung, Adminarchiv und fehlende Eigentümer-Löschknöpfe geprüft. Löschformular bei 320/390/768/1440 px bedienbar, keine erfassten JavaScript-/CSP-Fehler im erweiterten Lauf.
- Python-/JavaScript-Syntax, Repository-/Paketabgleich und Archivintegrität geprüft. Private Importadressen ausgeschlossen.
- Kein Live-Deployment, kein Zugriff auf produktive Daten, kein realer E-Mail-Versand, kein Docker-Neubau, kein Test auf physischen Mobilgeräten.
