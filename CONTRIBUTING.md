# Mitarbeit

1. Nur synthetische Konten/Belege oder ausdrücklich bereinigte Daten verwenden. Keine produktive Datenbank zum Entwickeln kopieren.
2. Python 3.12/3.13 und `requirements-test.txt` verwenden.
3. `python scripts/check_repository.py` und `python scripts/run_tests.py` ausführen. Tests in getrennten Prozessen lassen.
4. JavaScript mit `node --check` prüfen; bei Rechteänderungen zusätzlich `python check_upload_access.py` ausführen.
5. Nur Quellcode/ungeheime Konfiguration versionieren. Vor dem Commit den Index und vor dem Push die Änderungen manuell prüfen.
6. Rollen, Empfängersnapshots, Konto-/Sessionwiderruf und Trennung persönlicher/gemeinsamer Daten nicht abschwächen. Fehlend ist nicht null; Plan ist nicht Ist.
7. Keine automatischen Produktivdeployments oder Änderungen von Stimmrechten ohne separate fachliche Prüfung ergänzen.

Sicherheitslücken vertraulich melden, siehe `SECURITY.md`. Für Pull Requests und Issues keine personenbezogenen Screenshots oder Belege anhängen.
