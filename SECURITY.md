# Sicherheit

Dieses Repository enthält Quellcode und ausdrücklich bereinigte Gemeinschaftsdaten, keine produktiven Konten oder privaten Originalunterlagen. Es ist keine unabhängig sicherheitsgeprüfte Produktivplattform.

## Sicherheitsproblem melden

Keine Lücke mit ausnutzbaren Details oder personenbezogenen Daten in öffentlichen Issues melden. Falls vom Repository-Betreiber aktiviert, GitHubs **Private vulnerability reporting** verwenden. Andernfalls den Betreiber über seinen außerhalb dieses Repositorys bekannten privaten Kontaktweg erreichen. In diesem Paket ist noch kein echter Sicherheitskontakt festgelegt.

Keine Passwörter, Einmalcodes, Datenbankkopien, Eigentümerlisten oder Originalabrechnungen über Issues, Actions-Logs, Pull Requests oder Releases weitergeben.

## Betrieb

- Produktion nur mit HTTPS, eigenem zufälligem `SECRET_KEY`, geprüftem Admin und konfiguriertem E-Mail-Versand (SMTP oder Resend-HTTPS).
- Admin und Verwaltung: Passwort + E-Mail-OTP. Persönlich freigegebene Eigentümer ohne E-Mail: bewusst weniger stark abgesicherter Passwort-Sonderzugang nach einmaliger Aktivierung.
- Gemeinsame Uploads vorab auf Berechtigung, personenbezogene Angaben und Schadsoftware prüfen. Kein integrierter Malware-Scanner/Quarantäneprozess.
- Keine privaten Werte in den Vorschaumodus kopieren. Der Manifest-Schutz verhindert nicht jeden denkbaren fehlerhaften Import.
- Daten/Backups getrennt vom Repository, angemessen verschlüsselt und mit geprüfter Wiederherstellung halten.
- Neue Versionen zuerst in einer isolierten Umgebung testen, einschließlich Rollen, Dateilöschung, Freigaben und Sessionwiderruf.

## Repository-Schutz

`.gitignore` und `scripts/check_repository.py` sind zusätzliche Hilfen, keine Garantie gegen Datenabfluss. Gitignore entfernt keine schon versionierten Daten. Vor jedem Push `git diff --cached` und die vollständige Dateiliste prüfen. Bei bereits veröffentlichten Geheimnissen: Schlüssel widerrufen/rotieren, Zugriff begrenzen und die Git-Historie fachgerecht bereinigen. Ein späteres Löschen aus dem aktuellen Branch entfernt keine alten Kopien/Forks.

Resend-API-Schluessel ausschliesslich als geheime Servervariable speichern. Keine Provider-Rohfehler/Anmeldecodes loggen. Resend verarbeitet Empfaenger und Nachrichteninhalt; Datenschutz und Auftragsverarbeitung vor Echtnutzung pruefen. Details `MAILVERSAND-RESEND.md`.


## Persönliche Postfächer und gemeinsames Adressbuch

Neue Funktion getrennt vom bestehenden Portal-/Resend-Versand. Siehe [STARTLOGO-UND-EIGENES-POSTFACH.md](STARTLOGO-UND-EIGENES-POSTFACH.md): geprüfte gemeinsame Sichtbarkeit, private OAuth-/App-Passwort-Verbindungen, explizite Empfänger-/Anhangsprüfung, Grenzen und Anbieterregistrierung. Keine neuen Konten oder Zugangsänderungen beim Import. Hausverwaltung erhält keinen Zugang. Original-PDF und private Import-CSV gehören nicht ins Repository. `SECRET_KEY` für verschlüsselte Postfachdaten erhalten; Trennen löscht lokale Verbindung, Anbieterfreigaben separat widerrufen. Kein Live-Anbietertest.
