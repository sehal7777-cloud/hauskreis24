# Dein Projekt auf GitHub bringen

## Empfohlen: privates Repository + GitHub Desktop

1. Das Paket **Hauskreis-GitHub-ready.zip** herunterladen und entpacken.
2. Auf GitHub ein neues Repository mit dem Namen **hauskreis-24** erstellen. **Private** auswählen. Für den folgenden Import kein zusätzliches README und keine Lizenz automatisch erzeugen lassen.
3. Das leere Repository mit GitHub Desktop auf deinen Rechner klonen.
4. Den **Inhalt** des entpackten Ordners `hauskreis-24/` in den geklonten Repositoryordner kopieren. Auch `.github/`, `.gitignore` und die beiden leeren `.env.…example`-Vorlagen müssen mitkommen. Unter Unix sind Punktdateien eventuell ausgeblendet.
5. In GitHub Desktop die vollständige Änderungsliste prüfen. Es dürfen keine privaten ZIPs, PDFs, Eigentümerlisten, Datenbanken, Uploads oder echte `.env`-Dateien enthalten sein.
6. Commit erstellen, anschließend **Push origin** wählen.
7. Auf GitHub unter **Actions** die Prüfung abwarten. Grün bedeutet: die definierten Tests/Builds bestanden, **nicht** dass das Portal bereits gehostet oder rechtlich/sicherheitstechnisch abgenommen ist.

**Wichtig:** Nicht einfach das ZIP als Datei in GitHub ablegen. GitHub entpackt es nicht automatisch zu einem funktionsfähigen Quellcode-Repository.

## Alternative: Terminal

Im entpackten Quellcodeordner ausführen:

```bash
git init -b main
git add .
python scripts/check_repository.py
git diff --cached --stat
git diff --cached
```

Erst nach manueller Prüfung committen und die tatsächliche URL deines neu erstellten Repositorys einsetzen:

```bash
git commit -m "Hauskreis 24: geschütztes Eigentümerportal"
git remote add origin https://github.com/DEIN-KONTO/hauskreis-24.git
git push -u origin main
```

`DEIN-KONTO` ist ein zu ersetzender Platzhalter, keine angenommene GitHub-Adresse. Git ggf. vorher mit deinem eigenen Namen und deiner gewünschten Commit-E-Mail konfigurieren. Zum Anmelden GitHubs sichere Anmeldehilfe/SSH verwenden; keine Tokens in Remote-URLs, Befehlsprotokolle oder Dateien schreiben.

## Repository-Einstellungen

- Sichtbarkeit zunächst **Private**.
- Soweit für dein Konto/Repository verfügbar: Secret Scanning und Push Protection aktivieren.
- Bei Zusammenarbeit: Branchschutz bzw. Ruleset für `main` mit bestandenen CI-Prüfungen aktivieren.
- Dependabot-Datei ist enthalten; Aktualisierungen nicht ungeprüft zusammenführen.
- Private Vulnerability Reporting aktivieren, falls verfügbar, und einen echten vertraulichen Sicherheitskontakt festlegen.
- Keine produktiven SMTP-/App-Schlüssel für diesen Testworkflow erforderlich. Keine Schlüssel in Issues oder Pull Requests eintragen.

## Was ausdrücklich nicht hochgeladen wird

- `Hauskreis-Deployment-PRIVAT.zip` und `Hauskreis-Eigentuemer-PRIVAT.zip`;
- private Original-PDFs, Eigentümerlisten und persönliche Abrechnungsanteile;
- `private-data/`, `data/`, `uploads/`, `preview-data/`, Backups;
- `.env`, Schlüssel, Passwörter, Einmalcodes, Datenbanken.

Die enthaltenen Dateien in `freigegebene_daten/` sind die ausdrücklich bereinigten Gesamt-/Strukturdaten. Keine persönlichen Plananteile oder Namen. Trotzdem vor einer bewussten öffentlichen Veröffentlichung den gesamten Inhalt und deine Berechtigung prüfen.

`.gitignore` ist kein nachträglicher Löschmechanismus: Bereits eingecheckte private Inhalte bleiben in der Historie. Alte öffentliche Repositories mit vertraulichen Inhalten müssen separat bereinigt werden; dieses neue Paket ändert diese nicht.

## Nach dem Upload

Das Portal benötigt weiterhin Hosting mit Python/Docker, HTTPS, Datenhaltung und E-Mail-Versand. **GitHub Pages kann dieses Flask-Portal nicht betreiben.** Die Servereinrichtung steht in `README.md`. Das Hochladen selbst erzeugt noch keinen echten Admin- oder Eigentümerzugang.
