# Lokaler Paketcheck · 01.12.2026

- 99 automatisierte Tests in neun isolierten Suiten unter Python 3.13 bestanden.
- Synthetischer Chromium-Browsercheck für Admin-OTP, Offline-Aktivierung, Upload, Dubletten, Fremddateischutz und Admin-Löschung bestanden. Kein echter Mailversand.
- JavaScript- und Python-Syntax geprüft.
- Repository-Dateiliste geprüft; keine produktiven Datenbanken, privaten Originale, Eigentümerlisten oder echten Zugangsdaten enthalten.
- Zusätzliche Inhaltsprüfung auf ursprüngliche persönliche Bezeichnungen/Planbeispiele bestanden; diese wurden auch aus negativen Testbeispielen entfernt.
- Negativtest: explizit gestagte synthetische `.env` vom Schutzskript abgewiesen, ohne den Wert auszugeben.
- Acht typische private/Laufzeitpfade durch `.gitignore` ausgeschlossen.
- YAML-Dateien für GitHub Actions, Dependabot und Compose lokal auf Lesbarkeit geprüft.
- ZIP separat, ohne `.git`, Datenordner, Browserartefakte oder Testlogs erstellt.

Noch nicht ausgeführt: Upload/Push in ein echtes GitHub-Repository, tatsächlicher GitHub-Actions-Lauf, Docker-Build (Docker lokal nicht vorhanden), Python-3.12-Lauf, echte Serverbereitstellung, SMTP-/TLS-/Restore-Abnahme, rechtliche Prüfung oder unabhängiger Penetrationstest. Der Workflow bereitet Prüfungen für Python 3.12/3.13 und den Docker-Build vor; grüne GitHub-Statusprüfungen können erst dort entstehen.

Das Paket ist Quellcodeverwaltung, kein eingerichteter produktiver Adminzugang. Eigener Projektcode wurde nicht pauschal neu lizenziert. Separate vertrauliche Installationspakete niemals in dieses Repository übernehmen.


## Ergaenzung: Railway-Volume-Rechte

Neuer root-eigener Entrypoint korrigiert Volume-Rechte zur Laufzeit und startet die App danach mit UID/GID 10001 ohne zusaetzliche Gruppen. Echte lokale Root-zu-App-Integration mit synthetischen Bestandsdaten zweimal erfolgreich; Dateninhalt erhalten. Alle 99 App-Tests erneut bestanden. Docker-Build und Docker-Volume-Smokecheck sind im Workflow vorbereitet, lokal nicht ausgefuehrt. Gezieltes Reparaturpaket enthaelt nur Dockerfile und container_start.py. Siehe RAILWAY-VOLUME-FIX.md.


## Ergaenzung: HTTPS-Mail auf Railway Hobby

Gemeinsamer Resend-/TLS-SMTP-Transport, explizite Freigaben, ein Empfaenger je Aufruf, kein Redirect/SMTP-Fallback oder automatischer Retry bei unklarer Annahme. 115 Tests mit simuliertem Mailtransport bestanden, darunter echter App-OTP-Ablauf gegen HTTPS-Mock und Mailfehler ohne Session-Freigabe. Synthetischer Browsercheck bestanden. Kein echter API-Key, Versand, Admin-Konto oder Produktionszugriff. Echte Domainverifizierung, Zustellung und Build noch durchzufuehren.


## Persönliche Postfächer und gemeinsames Adressbuch

Neue Funktion getrennt vom bestehenden Portal-/Resend-Versand. Siehe [STARTLOGO-UND-EIGENES-POSTFACH.md](STARTLOGO-UND-EIGENES-POSTFACH.md): geprüfte gemeinsame Sichtbarkeit, private OAuth-/App-Passwort-Verbindungen, explizite Empfänger-/Anhangsprüfung, Grenzen und Anbieterregistrierung. Keine neuen Konten oder Zugangsänderungen beim Import. Hausverwaltung erhält keinen Zugang. Original-PDF und private Import-CSV gehören nicht ins Repository. `SECRET_KEY` für verschlüsselte Postfachdaten erhalten; Trennen löscht lokale Verbindung, Anbieterfreigaben separat widerrufen. Kein Live-Anbietertest.
