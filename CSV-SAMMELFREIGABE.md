# Einfacher: CSV-E-Mails hochladen und passende Eigentümer gemeinsam freigeben

Stand 01.12.2026 · Version `access-csv-1`. Programmupdate, noch nicht auf der laufenden Website installiert.

## Bedienung

1. Als Administration **Zugangsschutz / Freigabe** öffnen.
2. Im neuen Feld **E-Mail-CSV hochladen & gemeinsam freigeben** die private CSV auswählen und **CSV hochladen & Zuordnung prüfen** drücken.
3. Die App ordnet die Zeilen vorhandenen Eigentümerparteien zu und zeigt eine gemeinsame Vorschau: passende Parteien, gewählte E-Mail, bestehendes Konto oder nur Zugang zur Selbstaktivierung. Nicht passende Zeilen stehen mit Gründen unter Ausnahmen.
4. Einmal bestätigen, dass Identität/Berechtigung und die Zuordnung geprüft sind, dann **Alle … passenden Eigentümer freigeben** drücken. Nicht für jede Person einzeln eintragen oder klicken.

Bei abweichenden vorhandenen Kontakt-/Zugangsadressen oder in der Quelle gestrichenen Angaben gibt es jeweils eine zusätzliche **gemeinsame** Prüfbestätigung. Die bereits gelieferte private Adressbuch-CSV mit `label;units;email;crossed;review_note` ist direkt verwendbar. Keine erneute PDF-Auswertung nötig. Private CSV ausschließlich in der geschützten App hochladen, niemals ins Repository.

## Was die Sammelfreigabe macht

- Trägt die eindeutig gewählte Adresse bei der vorhandenen Eigentümerpartei ein.
- Erteilt die E-Mail-Zugangsfreigabe für diese Partei.
- Aktiviert ein bereits bestehendes einzelnes Eigentümerkonto, wenn Partei und vorhandene Anmeldeadresse dazu passen. Schon aktive passende Konten bleiben aktiv.
- Übernimmt die gewählte Adresse auch ins gemeinsame Eigentümer-Adressbuch; vorhandene zusätzliche Adressbucheinträge werden nicht pauschal gelöscht.
- Zeigt abschließend, wie viele Parteien zugelassen, bestehende Konten aktiviert/bereits aktiv und Parteien nur zur Selbstaktivierung zugelassen wurden.

**Keine neuen Konten, Passwörter, Einladungsmails oder Stimmen.** Existiert noch kein Konto, kann die freigegebene Person ihr eigenes Konto über den normalen Aktivierungsablauf mit E-Mail-Code und eigenem Passwort anlegen. Vorhandene Anmeldeadressen, Passwörter und Stimmrechtsfelder werden nicht überschrieben. Der normale Passwort-/E-Mail-Code-Login bleibt erhalten; dies ist keine Umgehung der Postfachbestätigung.

## CSV-Format und automatische Zuordnung

UTF-8, optional BOM, mit Kopfzeile; Semikolon, Komma oder Tab. Höchstens 1 MB / 300 Datenzeilen.

Erkannte Spalten:
- `email`, `E-Mail`, `E-Mail-Adresse` oder `emailadresse` — erforderlich.
- `units` / `Einheiten` — empfohlen; vollständige vorhandene Kennungen wie `254/001`, bei Mehrfacheigentümern alle Kennungen derselben Partei.
- `owner_id` / `Eigentümer-ID` — alternativ die **bestehende** interne Eigentümer-ID.
- `label`, `Name`, `Eigentümer` / `Eigentuemer` — optional; sofern angegeben, muss der Name zur vorhandenen Partei passen. Anrede, Groß-/Kleinschreibung und Klammerzusätze werden vereinheitlicht, keine unsichere Ähnlichkeitssuche.
- `crossed` / `gestrichen` mit `ja`, `yes`, `true` oder `1` — als gestrichene Quelle markieren.

Eine reine einspaltige E-Mail-Liste funktioniert, wenn die Adresse bereits eindeutig bei einer vorhandenen Partei oder deren bestehendem Eigentümerkonto hinterlegt ist. Mit völlig neuen E-Mail-Adressen allein lässt sich nicht sicher erkennen, wem sie gehören: dann Einheiten oder bestehende Eigentümer-ID ergänzen.

Mehrere CSV-Adressen derselben Partei: Eine vorhandene passende Konto-Anmeldeadresse hat Vorrang; ohne Konto kann eine in der CSV enthaltene bisherige Zugangs-/Kontaktadresse eindeutig weiterverwendet werden. Sonst werden mehrere mögliche Hauptadressen nicht willkürlich ausgewählt. Gleiche identische CSV-Zeilen ergeben nur eine Freigabe.

## Ausnahmen bleiben geschützt

Keine automatische Änderung bei widersprüchlichem Namen/Einheiten, unbekannter/entfernter Partei, entferntem Konto, bestehendem persönlichem Einmalcode-Zugang, mehreren Konten derselben Partei, Administrations-/Verwaltungszuordnung oder E-Mail-Kollision mit anderem Konto/anderer Partei/Verwaltungsfreigabe.

Weicht die CSV-Adresse von der bestehenden Konto-Anmeldeadresse ab, wird das Konto nicht still auf ein fremdes Postfach umgestellt. Ausnahmen werden einzeln begründet; alle übrigen passenden Parteien lassen sich dennoch zusammen freigeben. Eine Kontaktliste ist kein Ersatz für die vorgelagerte Identitäts-/Berechtigungsprüfung.

Die Vorschau allein verändert keine Daten. Endgültiges Bestätigen erfolgt transaktional: Ändern sich zwischen Vorschau und Freigabe Eigentümer-/Zugangsdaten, wird die komplette Freigabe mit Hinweis auf erneute Prüfung abgebrochen. Keine Teilfreigabe auf veralteter Grundlage. Vorschau ist benutzergebunden, einmalig, verschlüsselt und 30 Minuten gültig.

## Ohne Terminal installieren

Wenn der zuletzt gelieferte vollständige Hauskreis-Stand mit Startlogo/Postfach vorliegt: **Hauskreis-CSV-Sammelfreigabe-Korrektur.zip** entpacken und die enthaltenen Programmdateien im Hauptverzeichnis des bestehenden Repositories ersetzen, Ordner zusammenführen, `.github` übernehmen. Das Änderungs-ZIP enthält auch die letzten einzeiligen Kopfleistenkorrekturen und benötigt kein vorheriges separates Kopfleisten-Patch.

Ist der vorhandene Stand unklar oder älter, stattdessen beide vollständigen Archive **Hauskreis-CSV-Sammelfreigabe-Teil-1.zip** und **Teil-2.zip** derselben Veröffentlichung verwenden. Nicht die ZIP-Dateien selbst hochladen.

Vorher vorhandene Datenbank und Uploadspeicher regulär sichern. **Datenbank, Uploads, Railway-Volume, `DATA_DIR`, `SECRET_KEY`, `PUBLIC_URL`, Resend-/Mail- und sonstige Produktionsvariablen behalten.** Keine neue Datenbank einspielen. Das neue Modul wird über Dockerfile mit übernommen; die zusätzliche Tabelle `access_csv_previews` und ein Bereinigungstrigger werden automatisch additiv angelegt. Deployment abwarten, Seite neu laden; bei alter Ansicht den Browsercache der Seite leeren. Kein Terminal- oder neuer Hausverwaltungs-Setup-Schritt erforderlich.

## Datenschutz und Sicherheit

Nur Administration, mit bestehender geschützter Anmeldung und CSRF-Prüfung. Gäste, normale Eigentümer und eingeschränkte Hausverwaltung können keine CSV-Zugänge freigeben. Im öffentlichen Vorschaumodus sind beide Import-/Freigaberouten gesperrt.

CSV-Inhalte der Vorschau werden mit einem aus dem bestehenden `SECRET_KEY` abgeleiteten Schlüssel verschlüsselt. Das ersetzt keinen Schutz von Server und Schlüssel und ist keine Ende-zu-Ende-Verschlüsselung. Nach bestätigter Freigabe wird der Vorschauinhalt entfernt; abgelaufene Vorschauen werden beim nächsten CSV-Upload bereinigt. Ohne weiteren Upload können abgelaufene verschlüsselte Daten bis zur betrieblichen Bereinigung gespeichert bleiben. Bei Entfernen des zugehörigen Administrationskontos werden seine CSV-Vorschauen aus der aktiven Datenbank gelöscht. Backups und angemessene regelmäßige Löschfristen muss der Betreiber gesondert berücksichtigen. Im Audit stehen nur Aktions-/Anzahlhinweise, nicht die komplette CSV.

Es erfolgt kein produktiver Import durch das Herunterladen oder Installieren dieses Pakets und kein automatischer Mailversand. Alle echten Freigaben werden erst durch den beschriebenen Admin-Klick in der eigenen Installation ausgelöst. Der bereits eingerichtete eingeschränkte Hausverwaltungszugang bleibt unverändert.

## Prüfung

19 neue synthetische Backendtests und ein neuer Chromium-Ablauf prüfen Zuordnung, gemeinsamen Abschluss, unveränderte Kontenzahl/Passwörter/Rollen/Stimmrechte, doppelte/mehrdeutige Einträge, Adresskollisionen, Anmeldeadressschutz, abgelaufene/veraltete/einmalige benutzergebundene Vorschauen, Verschlüsselung, Sonderzugänge, Quellenstreichung, Ersetzungsbestätigung, Verwaltungs-/Gast-/CSRF-/Vorschausperren und Mobilbreiten 320–1440 px. Keine echten Eigentümerdaten oder Anbieteraufrufe in Tests, keine produktiven Freigaben oder Nachrichten. Keine Live-Installation oder physische Mobilgeräteprüfung durchgeführt.

Abschlussprüfung dieser Veröffentlichung: **262 synthetische Backendtests in 20 Suiten und 14 Chromium-Browserprüfungen bestanden**. Python-/JavaScript-Syntax bestanden. Abschließender Repository-/Paketabgleich schließt die privaten Importadressen aus. Kein Docker-Neubau und kein produktiver Import in dieser Umgebung.
