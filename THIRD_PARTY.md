# Drittanbieter

## PDF.js

Die lokal mitgelieferte PDF.js-Distribution unter `static/vendor/pdfjs/` dient der PDF-Ansicht ohne CDN. Die vorhandenen Dateien `LICENSE` und `NOTICE.txt` in diesem Ordner bleiben unverändert erhalten. Ihre Bedingungen gelten für diese Drittanbieterdateien unabhängig von der Lizenzentscheidung für den eigenen Projektcode.

## Python-Abhängigkeiten

Laufzeitabhängigkeiten: Flask, Werkzeug, ReportLab und Gunicorn, versioniert in `requirements.txt`. Testabhängigkeiten: pypdf und Playwright in `requirements-test.txt`. Für jede Abhängigkeit gelten deren eigene Lizenzbedingungen; vor Weiterverteilung die installierten Pakete und zugehörigen Hinweise prüfen.

GitHub-Actions-Workflows verwenden veröffentlichte Actions von `actions/checkout`, `actions/setup-python` und `actions/setup-node`. Docker-/CI-Builds beziehen ihre jeweiligen Images/Pakete extern. Diese Hinweise stellen keine vollständige rechtliche Lizenzprüfung dar.
