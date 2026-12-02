# Railway: Schreibrechte fuer /data korrigieren

## Ursache

`PermissionError: [Errno 13] Permission denied: '/data/uploads'` bedeutet, dass der eingeschraenkte App-Benutzer nicht in das gemountete Daten-Volume schreiben kann. Ein `chown` beim Image-Build reicht nicht: Das spaeter gemountete Volume ueberdeckt den Image-Ordner.

## Gezielte Aktualisierung im Browser

1. Das separate ZIP `Hauskreis-Railway-Volume-Fix.zip` herunterladen und entpacken.
2. Im bestehenden GitHub-Repository `Add file -> Upload files` waehlen.
3. **Beide Dateien aus dem ZIP direkt ins Hauptverzeichnis** laden: `Dockerfile` (ersetzt die vorhandene Datei) und `container_start.py` (neu). Nicht das ZIP selbst, keinen zusaetzlichen Unterordner und keine privaten Unterlagen hochladen.
4. Commit speichern. Railway muss danach den **neuen Commit neu bauen und deployen**, nicht nur das alte Image neu starten. Build-Kontext muss das Repository-Hauptverzeichnis mit diesem Dockerfile sein.
5. In Railway bleibt das vorhandene Volume am gleichen Service unter `/data` eingebunden; `DATA_DIR=/data`. Die Variable `RAILWAY_RUN_UID=0` fuer den kurzen Startschritt beibehalten. `APP_PREVIEW=0`, `SECRET_KEY` und DNS nicht aendern.
6. Im neuen Log sollte stehen: `Containerstart: Datenrechte bereit; App laeuft mit UID 10001.` Danach erst startet Gunicorn.
7. Wenn diese Zeile fehlt, verwendet der Deploy noch nicht den neuen Dockerfile/Entrypoint. Bei erneutem Fehler neue letzte Logzeilen pruefen.

Kein Volume loeschen und kein `chmod 777` verwenden. Bereits vorhandene Nutzdaten werden nicht geloescht. Vorhandene Serverdaten vor Wartung soweit moeglich sichern; das Volume nicht durch den leeren GitHub-Quellcode ersetzen.

## Sicherheitsmodell

Der Entrypoint beginnt kurz als Container-root, korrigiert ausschliesslich Eigentuemerschaft und restriktive Berechtigungen im konfigurierten Daten-Volume und wechselt dann **vor dem App-Import** fest zu UID/GID 10001. Zusaetzliche Gruppen werden entfernt. Die eigentliche Web-App laeuft nicht als root. Symlinks, fremde verschachtelte Mounts und Dateien mit mehreren Hardlinks im Datenbereich werden zur manuellen Pruefung abgewiesen; es werden keine Ziele ausserhalb des Datenbereichs rekursiv bearbeitet.

Diese Korrektur richtet kein Admin-Konto und keinen SMTP-Dienst ein und umgeht keine Anmeldung.

## Pruefstand

Lokal unter Linux mit einem echten root-eigenen Testordner und anschliessendem Privilegienwechsel geprueft: zwei aufeinanderfolgende Starts, UID/GID 10001, keine Zusatzgruppen, Schreibzugriff, Bestandsdatei unveraendert, neue Dateien nur fuer den Besitzer lesbar/schreibbar. Alle bestehenden 99 App-Tests nach der Aenderung erneut bestanden. Docker-Build lokal weiterhin mangels Docker nicht ausgefuehrt; die enthaltene GitHub CI prueft nach Upload auch den Image-Build und einen Root-Volume-Starttest.

Bei `docker compose` enthaelt die aktualisierte vollstaendige Repository-Version die fuer den kurzen Entrypoint benoetigten Linux-Capabilities explizit. Die Web-App verliert die Rootrechte vor dem Start. Wer eine eigene Containerkonfiguration mit `cap_drop: ALL` verwendet, muss deren Startkonzept passend anpassen; das gezielte Zwei-Dateien-ZIP ist primaer fuer den Railway-Standardbetrieb vorgesehen.
