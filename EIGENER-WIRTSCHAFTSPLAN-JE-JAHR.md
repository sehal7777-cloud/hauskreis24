# Eigener Wirtschaftsplan je Wohnung und Planjahr

Stand 01.12.2026 · Version `personal-plans-1`. Programmupdate, noch kein Live-Deployment und kein produktiver Upload.

## So verwenden Eigentümer die Funktion

1. **Wohnungsspiegel → eigene Wohnung → Wirtschaftsplan** öffnen.
2. Ohne eigenen Plan steht dort **Vorläufige Plananzeige**. Bisher erfasste Zahlen sind als separater Informationsstand gekennzeichnet, nicht als persönlicher Originalplan ausgegeben.
3. **Eigenen Wirtschaftsplan hochladen** wählen, eigene Wohnung und **Planjahr** auswählen, PDF hinzufügen.
4. **Wohnung, Jahr & Datei prüfen** zeigt die gemeinsame Vorschau. Wohnung, Jahr und Berechtigung einmal bestätigen, dann speichern.
5. Gibt es für genau diese Wohnung und dieses Jahr schon einen Plan, zeigt die Vorschau die bisherige(n) Datei(en). Erst nach zusätzlichem Häkchen **bewusst ersetzen** und **Planjahr … jetzt ersetzen** wird die neue Fassung aktuell.

**Beispiel:** Ein neuer Plan 2028 bleibt neben 2027 erhalten. Ein korrigierter Plan 2027 ersetzt nur die aktuelle Fassung 2027 derselben Wohnung, nicht 2028 und nicht den Plan einer anderen Wohnung. Bei mehreren Wohnungen jede Datei ausdrücklich der richtigen eigenen Wohnung zuordnen.

Eine identische aktuelle PDF für dieselbe Wohnung und dasselbe Jahr erzeugt keine zweite Kopie und ersetzt nichts. Eine bereits anderweitig hinterlegte/archivierte identische Datei wird nicht still einem anderen Planjahr zugeordnet. Jahr und tatsächlichen Inhalt prüfen. Der Jahreswert wird nicht aus Dateiname oder Uploaddatum geraten.

## Sichtbarkeit, Ersatz und Archiv

Normale Eigentümerkonten können ausschließlich ihre eigenen aktuell zugeordneten Wohnungen auswählen. Die Administration kann Wohnungspläne verwalten; Gäste und die eingeschränkte Hausverwaltung nicht. Kein Upload in eine reine Haus-/Gemeinschaftsakte und keine Gemeinschaftsfreigabe eines persönlichen Plans. Der Server erzwingt die private Wohnungszuordnung auch bei manipulierten Formularen.

Die private Dokumentberechtigung verlangt wie bisher aktuelle Wohnungszuordnung **und** Freigabe des betreffenden Kontos im Empfängersnapshot der Datei. Ein neuer Zugang oder Eigentümerwechsel erhält dadurch nicht automatisch alte persönliche Unterlagen. Ist ein bereits vorhandener Plan für das Konto nicht freigegeben, muss die Administration die Zuordnung prüfen; die Ersatzvorschau legt fremde Dateinamen nicht offen.

Ersetzte Fassungen verschwinden aus der aktuellen Datei-/Planliste und dem aktuellen Wohnungsbericht. Sie bleiben geschützt unter **Ersetzte Fassungen** mit Jahr und Ersetzungszeitpunkt erreichbar. Das ist eine Ersetzung der aktuellen Ablage, **keine unwiderrufliche physische Löschung des Originals**. Andere Jahre bleiben unverändert. Ein gelöschter aktueller Plan lässt ältere Archivfassungen nicht automatisch wieder aktuell werden.

Falls in einem bisherigen Datenstand mehrere Pläne derselben Wohnung und desselben Jahres liegen, werden diese nicht beim Update still bereinigt. Die neue Ersatzvorschau nennt sie gemeinsam; die bestätigte neue Fassung ersetzt dann genau diesen Jahresbestand. Der bestehende allgemeine Dokumentupload und die administrative Jahreskorrektur können eine vorhandene aktuelle Fassung nicht ohne diese Ersatzbestätigung überschreiben.

## Dokument und Beträge bleiben getrennt

Der Upload ersetzt den **persönlichen PDF-Plan**, nicht automatisch die darin enthaltenen Zahlen. Bisher erfasste Planwerte stehen getrennt unter **Bisherige erfasste Planwerte · separat vom hochgeladenen PDF**. Ohne eigenen Plan wird die Plananzeige als vorläufig gekennzeichnet. Keine fehlenden Beträge werden als null Euro erfunden.

Ein bestehender, direkt mit einer ersetzten PDF verknüpfter Planwert behält seinen Betrag, verliert aber die Quellen-/Abdeckungsbestätigung und benötigt einen erneuten Abgleich. Offene Zahlenübernahme-Vorschauen der alten Fassung werden ungültig. Ersetzte Dateien können nicht erneut als aktuelle Zahlenquelle bestätigt werden. Auch Löschen/Jahreskorrektur eines unmittelbar verknüpften Plans nimmt dessen bisherige Quellenbestätigung zurück. Nicht betroffene Jahre, Gemeinschaftspläne, Ist-Kosten und Zahlungen werden dadurch nicht geändert.

Die vorhandene kontrollierte administrative PDF-Zahlenprüfung bleibt ein separater Schritt. Kein ungeprüftes OCR-/PDF-Ergebnis wird automatisch gebucht, verteilt oder als neue Hausgeldfälligkeit bestätigt. Ein Upload bestätigt weder die rechnerische Richtigkeit noch einen rechtswirksamen Beschluss.

## Dateien und Vorschau

- Lesbare, unverschlüsselte **PDF**, höchstens **15 MB** und **500 Seiten**; keine CSV-/Excel-Datei anstelle des persönlichen Originalplans.
- Eigene Wohnung und Planjahr 1900–2200 ausdrücklich wählen.
- Vor Speichern keine Änderung der aktuellen Dokumente. Vorschau wird verschlüsselt vorgehalten, ist kontogebunden, einmalig und 30 Minuten gültig.
- Ein neuer gespeicherter Vorschauentwurf desselben Kontos verwirft dessen noch offene vorherige Uploadvorschau. Das schont Speicher und verhindert versehentliches Bestätigen eines alten Entwurfs.
- Ändern sich Wohnungseigentümerzuordnung, bestehender Planbestand oder Dokumentmetadaten während der Prüfung, stoppt der Abschluss zur erneuten Prüfung. Keine stille parallele Überschreibung.
- Originaldateien und Archiv bleiben serverseitig geschützt, aber nicht Ende-zu-Ende verschlüsselt. Format-/Lesbarkeitsprüfung ist kein Virenscanner. Eigentümer müssen die Berechtigung und Dateiinhalte selbst prüfen.

Nach bestätigtem Speichern wird der Vorschauinhalt entfernt. Abgelaufene Vorschauen werden beim nächsten persönlichen Plan-Upload bereinigt; ohne spätere Nutzung kann die abgelaufene verschlüsselte Kopie bis zur betrieblichen Bereinigung bestehen bleiben. Kontoentfernung/Parteientfernung entfernt zugehörige offene Vorschauen aus der aktiven Datenbank. Betreiber muss regelmäßige Bereinigung, Archivfristen und Backups gesondert festlegen. Bereits heruntergeladene Kopien werden durch Ersetzen nicht entfernt.

## Ohne Terminal installieren

**Für den zuletzt gelieferten vollständigen Stand mit Startlogo/Postfach:** `Hauskreis-Eigener-Wirtschaftsplan-Korrektur.zip` entpacken und dessen Dateien im Hauptverzeichnis des bestehenden Repositories ersetzen, Ordner zusammenführen. Versteckten Ordner `.github` mit übernehmen. Dieses kumulative Änderungsupdate enthält auch die letzten CSV-Sammelfreigabe- und einzeiligen Kopfleistenkorrekturen.

**Bei unklarem/älterem Programmstand:** stattdessen beide vollständigen Teile `Hauskreis-Eigener-Wirtschaftsplan-Teil-1.zip` und `Teil-2.zip` dieser Veröffentlichung verwenden. Beide entpacken, Inhalte ins Hauptverzeichnis hochladen; nicht die ZIP-Dateien selbst. Das Gesamtarchiv ist eine Alternative zu beiden Teilen, wenn kein Uploadlimit besteht.

Vorher vorhandene Datenbank und Uploadspeicher regulär sichern. **Unverändert behalten:** Datenbank, Uploads, Railway-Volume, `DATA_DIR`, `SECRET_KEY`, `PUBLIC_URL`, alle produktiven Mail-/Resend- und sonstigen Umgebungsvariablen sowie bestehende Konten und Hausverwaltungsfreigaben. Keine Datenbank ersetzen oder neu initialisieren. Der bestehende `SECRET_KEY` schützt auch die Vorschauverschlüsselung.

Das neue Python-Modul ist im Dockerfile enthalten. Zwei Tabellen (`personal_plan_revisions`, `personal_plan_previews`) und zwei Bereinigungstrigger werden automatisch additiv angelegt. Alte Dateien/Finanzwerte werden beim Start nicht pauschal ersetzt, gelöscht oder neu importiert. Deployment abwarten, Website neu laden; falls nötig Browsercache für die Seite leeren. Keine manuelle Terminalmigration, keine erneute Hausverwaltungseinrichtung.

## Geprüft und Grenzen

**280 synthetische Backendtests in 21 Suiten und 15 Chromium-Browserprüfungen bestanden.** Darunter 18 neue Backendtests und ein Eigentümer-Browserlauf für private Wohnungszuordnung, Jahr/PDF-Auswahl, Vorschau ohne vorzeitige Schreibwirkung, identische Datei, neue Jahre, bestätigten gleichjährigen Ersatz, unveränderte andere Jahre/Beträge, Quellenneuprüfung, geschütztes Archiv, Sonderfälle alter Mehrfachfassungen, ungültige/abgelaufene/einmalige Vorschauen, parallele Bestandsänderung, Schreibfehler-Rollback, Rechte/CSRF/Vorschausperren und Breiten 320/390/768/1440 px. Bisherige Chat-/Sprach-, CSV-, Mail-, Finanz- und Verwaltungsprüfungen ebenfalls bestanden. Python-/JavaScript-Syntax und abschließender Repository-/Paketabgleich geprüft.

Ausschließlich synthetische PDF-Dateien und Testkonten. **Keine produktiven Uploads, Konten, Freigaben, E-Mails oder Deployments ausgeführt.** Kein Docker-Neubau in dieser Umgebung und keine physischen Mobilgeräte geprüft. Der Betreiber muss die sichere Original- und Backupaufbewahrung fachlich und rechtlich festlegen.
