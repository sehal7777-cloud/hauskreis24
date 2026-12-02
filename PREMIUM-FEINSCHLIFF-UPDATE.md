# Premium-Feinschliff · Programmdateien ersetzen

Stand: 01.12.2026. Auf dem bisherigen Stand aufgebaut, einschließlich der bereits eingerichteten Hausverwaltungsfunktion. Keine erneute Anlage oder Umwandlung bestehender Konten erforderlich. Kein Pflicht-Terminalschritt.

## Installation ohne Datenverlust

1. Bestehende Datenbank und Uploadspeicher regulär sichern.
2. **Beide Teilarchive derselben Veröffentlichung** entpacken.
3. Inhalte beider Teile ins Hauptverzeichnis des bestehenden Repositories hochladen. Gleichnamige Programmdateien ersetzen, Ordner zusammenführen. Nicht die ZIP-Dateien selbst hochladen. Teil 2 kann ebenfalls Dateien für das Hauptverzeichnis enthalten.
4. `static`, `templates`, `scripts`, `.github`, die neuen Python-Module und `waste_calendar.json` vollständig übernehmen. Der Dockerfile enthält die neuen Dateien ebenfalls.
5. Erfolgreiches Deployment abwarten und die Website neu laden. Bei alter Darstellung Browsercache für die Seite leeren. Neue Asset-Version: `premium-refinement-1`.

**Unbedingt erhalten:** Datenbank, Uploadspeicher/Railway-Volume, `DATA_DIR`, Schlüssel, E-Mail-Konfiguration und andere produktive Umgebungsvariablen. Das Update ergänzt zwei Datenbanktabellen (`chat_audio`, `retired_owners`) mit `CREATE TABLE IF NOT EXISTS`; keine Datenbankdatei mitliefern oder ersetzen. Es aktiviert beim Start keine echten Konten und verschickt keine E-Mail. Der vorhandene Verwaltungszugang bleibt unverändert.

## Bestehende Eigentümerkonten gemeinsam freigeben

Nach Installation als Administration **Zugangsschutz → Bestehende Eigentümerkonten gemeinsam freigeben → Bestehende Konten prüfen** öffnen.

Die Vorschau trennt geeignete Konten von Fällen zur Einzelprüfung. Nur bereits angelegte Eigentümerkonten mit **eindeutiger bestehender Partei und aktiver, geprüfter E-Mail-Zugangsfreigabe** kommen infrage. Identitäts-/Berechtigungsprüfung und Sammelfreigabe ausdrücklich bestätigen.

- Keine Konten aus Kontakt-E-Mail-Adressen erzeugen.
- Keine E-Mail-Bestätigung umgehen und keine neuen Stimmrechte vergeben.
- Bei mehreren Konten derselben Partei, fehlender Zuordnung, widerrufener E-Mail-Freigabe, entfernten Parteien oder gelöschten Konten keine automatische Freigabe.
- Persönlich eingerichtete Sonderzugänge ohne E-Mail bleiben im gesonderten Einmalcode-Verfahren.
- Bereits aktive Konten bleiben aktiv; nur geeignete gesperrte Konten werden wieder freigegeben.

**Das Paket hat auf der laufenden Website noch keine Konten freigeschaltet.** Der bestätigte administrative Schritt erfolgt im Programm, nicht im Serverterminal. Sperren und Entfernen bleiben der Administration vorbehalten.

## Eigentümer und zentrale Daten bearbeiten / entfernen

Unter **Eigentümer** gibt es je Partei **Bearbeiten** und **Entfernen**. Name, Postanschrift und Hinweise lassen sich korrigieren. Kontakt-E-Mail bleibt separat bearbeitbar; sie verändert nicht automatisch die Anmeldeadresse. Wohnungszuordnungen werden nicht still durch Freitext geändert.

„Entfernen“ nimmt die Partei aus dem aktiven Verzeichnis, löscht deren Kontakt-E-Mail und sperrt zugehörige Zugänge/Sitzungen. Historische Namen und notwendige Referenzen in geschützten Unterlagen, Prüfprotokollen, Wohnungen und Verfahren bleiben erhalten. Dies ist **keine vollständige datenschutzrechtliche Löschung aller historischen Daten** und keine automatische Übertragung von Wohnungen. Während eines offenen formellen Verfahrens bzw. bei einem zugehörigen Administrationskonto stoppt der Vorgang zur gesonderten Prüfung.

Maßnahmen sind weiterhin administrativ bearbeitbar und jetzt im Vorgangsdialog löschbar. Verknüpfte Dokumente oder Kostenanteile verhindern eine unbemerkte Kaskadenlöschung. Freigegebene Jahreszahlen werden durch das Löschen eines Vorgangs nicht automatisch verändert. Finanzwerte, Originalbelege und fachliche Zuordnungen bleiben getrennt zu prüfen.

**E-Mail direkt aus der App:** Unter Eigentümer je Partei „Schreiben“ oder oben „E-Mail an alle“. Empfänger und Nachricht zuerst prüfen, danach ausdrücklich senden. Einzelzustellung je Adresse, keine Offenlegung anderer Empfänger. Der bestehende Maildienst/Versand-Worker muss funktionieren; kein `mailto` und keine automatische Einladung.

## Austausch mit echten Sprachnachrichten

Der große Austausch-Titel entfällt, der Chat nutzt mehr Bildschirmfläche. Größere Nachrichten- und Eingabeschrift, Emojiauswahl und zurückhaltende Animation; Systemeinstellung „Bewegung reduzieren“ wird beachtet.

**Mikrofon → aufnehmen → stoppen → anhören → Aufnahme senden** oder **Verwerfen**. Bis zum bewussten Senden bleibt die Aufnahme im Browser. Keine Diktierfunktion und keine automatische Transkription. Aufnahmen sind optional, auf zwei Minuten und 8 MB begrenzt. HTTPS, ein unterstützter Browser und Mikrofonfreigabe sind erforderlich. Bei verweigerter Freigabe erscheint eine verständliche Meldung. Kamera und Standort bleiben gesperrt.

Gesendete Audio-Nachrichten sind nur im geschützten Gemeinschaftschat für freigeschaltete Eigentümer/Administration abrufbar, nicht für Gäste oder Hausverwaltung. Keine Ende-zu-Ende-Verschlüsselung. Beim Verlassen des Chats wird eine laufende Aufnahme beendet/verworfen und das Mikrofon freigegeben. Bei Versandfehler bleibt der lokale Entwurf bis zum Verwerfen oder Verlassen erhalten. Wiederholung desselben Versandversuchs erzeugt keine doppelte Nachricht. Neue Textnachrichten ersetzen nicht das bereits vorhandene Audioelement. Beim Löschen eines Themas werden dessen aktive Audiodaten mit entfernt.

Keine heimlichen Aufnahmen anderer Personen teilen. Datenschutzhinweise wurden um Audiobeiträge ergänzt; Aufbewahrungsfristen und Betreiberangaben sind weiterhin vom Betreiber zu prüfen. Physische iPhone-/Android-Geräte wurden nicht getestet; die echte Aufnahme, Vorschau und Wiedergabe wurden in Chromium mit synthetischer Audioquelle geprüft.

## Wohnungsspiegel, Grafiken und Menü

Die fünf Bereiche unter der Wohnungsnummer sind als übersichtliche Boxen gestaltet: **Kosten & Zahlungen, Dateien, Maßnahmen, Jahresabrechnung, Wirtschaftsplan**. Mobil zweispaltig mit einer abschließenden breiten Box.

Die Betragsbeschriftungen im X-/Y-Kostenvergleich stehen in einer letzten Vordergrundebene mit weißem Schutzrand. Damit laufen die Verbindungslinien nicht mehr durch Zahlen wie beim Hausmeister-Vergleich. Werte, Quellen, zeitliche Abstände, Datenlücken, Zoom/Pan und Exporte bleiben erhalten.

Auf mobilen Ansichten öffnet ein horizontaler Zug vom linken Bildschirmrand das Menü. Die vorhandenen Schließwege bleiben erhalten: Schaltfläche, Außenklick, Navigation, Startseite, Escape und Linkswischen.

## Dokumente und Suche

Dokumente erscheinen geordnet nach ihrem vorhandenen Dokumenttyp. Jahr und Bereich (Gemeinschaft/persönlich geschützt) lassen sich filtern. Die Suche berücksichtigt **Dateiname, Jahr und sichtbare Dokumentangaben**, auch mit mehreren Suchbegriffen; sie ist **keine PDF-Volltextsuche und keine OCR**. Ergebnisse werden aktualisiert, ohne das Suchfeld bei jedem Buchstaben neu aufzubauen. Freigaben und Rechte ändern sich dabei nicht.

Originale öffnen weiterhin im schließbaren PDF-Viewer. Rechnungsprüfung und bestätigte Zahlenübernahme bleiben getrennte, administrativ kontrollierte Schritte. Die Hausverwaltung bleibt auf PDF-Rechnungseinreichung und eigenen Einreichungsstatus beschränkt.

## Taschenrechner in der Kopfleiste

Neben Austausch befindet sich ein aufklappbarer Taschenrechner mit Grundrechenarten, Klammern, Dezimalkomma und Prozenten (Prozent = Division durch 100). Er rechnet lokal, führt keinen eingegebenen Programmcode aus und verändert keine Finanzdaten. Division durch null wird abgefangen. Ergebnis ist eine Rechenhilfe, keine automatisch gebuchte oder rechtlich geprüfte Abrechnung.

## Amtlicher Abfallkalender für alle neun Hausadressen

Der amtliche Kalender wurde **je Hausadresse einzeln** abgerufen, einschließlich Prüfung der Adresse im ICS-Ergebnis:

- Dresdener Straße **2, 4, 6, 8, 10, 12**
- Friedrichstraße **20, 22, 24**, jeweils **28832 Achim**

Quelle: [Landkreis Verden – Abfuhrtermine](https://www.landkreis-verden.de/portal/seiten/abfuhrtermine-abfall-901002051-20600.html), amtlicher Kalenderdienst `https://lkv.landkreis-verden.de/WasteManagementVerden/WasteManagementServlet`.

Enthalten sind die im Abruf verfügbaren Termine für **Dezember 2026 und 2027**: 18 einzeln geprüfte Adress-/Jahreskalender. Keine fremden Städte, keine ausgedachten Wiederholungsregeln. Gelber Sack gelb, Restabfall dunkel, Papier blau und Bio braun; Termine darunter. Ein Klick öffnet die Monats-Terminansicht mit Hausauswahl und ICS-Download. Standard ist Dresdener Straße 2; die Kalenderauswahl ändert die angezeigte Adresse für die laufende Ansicht.

**Wichtig:** Restabfall im Zwei- und Vierwochenrhythmus sind Alternativen abhängig vom tatsächlichen Behälter, nicht zusätzliche Leerungen. In der Kopfleiste wird der Zweiwochenrhythmus angezeigt; beide amtlichen Varianten stehen in der Kalenderansicht. Die vier wichtigsten Arten erscheinen oben; Weihnachtsbäume/weitere veröffentlichte Sammelarten stehen in der Terminliste.

Die Daten sind ein **geprüfter Kalenderstand**, kein dauerhaft automatisch aktualisiertes Live-Abonnement. Kurzfristige Ausfälle/Verschiebungen in **AbfallApp VER** bzw. im verlinkten amtlichen Kalender prüfen. Nach dem enthaltenen Zeitraum werden keine Termine hochgerechnet; es erscheint kein erfundener nächster Termin. Für spätere Kalenderstände ist ein neues geprüftes Datenupdate erforderlich.

## Prüfungen und Bereitstellungsstatus

- 210 Tests in 17 getrennten Testsuiten.
- Elf synthetische Browserprüfungen einschließlich echter MediaRecorder-Aufnahme, Vorschau, Versand, Wiedergabe, Freigabeschutz, Suchfokus, Kalender/Hausauswahl, Taschenrechner und Menügeste.
- Responsive Prüfungen bis 320 Pixel; JavaScript-/Python-Syntax und Repository-Datenschutzscanner.
- Keine echten Konten, Passwörter, privaten Eigentümerdateien oder produktiven E-Mails im Paket; kein echter Versand bei Tests.

**Lokal umgesetzt und geprüft, nicht durch die Assistenz auf der laufenden Website installiert.**
