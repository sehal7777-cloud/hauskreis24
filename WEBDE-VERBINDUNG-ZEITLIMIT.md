> **Aktuelle Rechte beachten:** Seit `admin-portal-google-1` ist der direkte zentrale Portalversand nur der Administration erlaubt. Eigentümer nutzen ihr eigenes Postfach und erhalten keinen Portal-Ausweichknopf. Die WEB.DE-Zeitlimits bleiben gültig. Aktuell: [ADMIN-PORTALMAIL-UND-GOOGLE.md](ADMIN-PORTALMAIL-UND-GOOGLE.md).

# „Verbindung prüfen & speichern“ hängt – WEB.DE-Korrektur

Stand `webde-timeout-1`. Ergänzung zum Portalversand `owner-portal-mail-1`. Kein bereits ausgeführtes Deployment dieser Korrektur.

## Feststellung und Grenze der Diagnose

Die öffentliche Website lieferte zum Prüfzeitpunkt die Portalmail-Version `owner-portal-mail-1` einschließlich Portalversand aus. Der gemeldete Knopf „Verbindung prüfen & speichern“ gehört zum optionalen WEB.DE-Postfachanschluss, nicht zum Portalversand.

Der bisherige Test nutzte lediglich einen SMTP-Sockettimeout, jedoch keine feste Gesamtfrist einschließlich DNS-Auflösung, TLS, Anmeldung und Verbindungsabschluss. Auch der Browser wartete ohne eigene feste Grenze auf die Serverantwort. Das konnte einen minutenlang wartenden Eindruck verursachen. Welche konkrete Netz-/Anbieterursache die Anfrage des Nutzers hatte, wurde mangels authentifiziertem Server-/Anbieterprotokoll nicht festgestellt. Keine privaten Zugänge wurden getestet oder abgefragt.

## Korrektur

- Der WEB.DE-Verbindungstest läuft isoliert und wird vom Portalserver nach spätestens **18 Sekunden Testlaufzeit** beendet. Start-/Wartezeit einer Serveranfrage kommt gegebenenfalls hinzu.
- Der begrenzte Testprozess erhält die Zugangsdaten nur über seinen Eingabekanal, nicht als Kommandoargumente, Umgebungsvariablen, Logausgabe oder Dateien. Er kann keine Datenbankverbindung speichern. Nach einem Testtimeout wird der Prozess beendet und abgewartet; danach erfolgt keine verspätete Speicherung.
- Der Browser bricht sein Warten auf den WEB.DE-Aufruf zusätzlich nach **28 Sekunden** ab. Das bedeutet dann nicht automatisch, dass der Server nichts gespeichert hat: bei fehlender Bestätigung erst den neuen Statusknopf nutzen und nicht mehrfach neu verbinden.
- Fortschritt, App-Passwortablehnung, TLS-/Netzfehler und Zeitüberschreitung werden dauerhaft **im Dialog** angezeigt, nicht nur in einer kurz sichtbaren Meldung.
- Der Prüfknopf wird danach wieder bedienbar, das App-Passwortfeld nach einem Fehler geleert.
- **Verbindungsstatus neu laden** prüft, ob bereits eine Postfachverbindung gespeichert ist. Eine frühere gespeicherte Verbindung ist kein Nachweis, dass neue Zugangsdaten geprüft wurden. Wenn keine gespeichert ist und ein Test noch läuft, dessen Zeitlimit abwarten.
- **Stattdessen Portalversand öffnen** führt direkt zurück zum bereits vorhandenen Portalweg. Wird ein offener Verbindungsdialog verlassen, reißt ein späteres Testergebnis nicht die neu geöffnete Ansicht auf und verwirft nicht deren Nachrichtentext.
- Ein Verbindungstest sendet keine E-Mail. Sicherheitsmails, Portalversand, private OAuth-Verbindungen, bestehende Konten und Dateien bleiben unverändert.

## Welcher Fehler bedeutet was?

**App-Passwort abgelehnt:** Eigene vollständige @web.de-Adresse und aktuelles App-Passwort für externe Anwendungen prüfen. Nicht das normale Hauptpasswort verwenden. WEB.DE-Zugriff für externe Mailprogramme muss gegebenenfalls im eigenen Konto erlaubt werden.

**Zeitlimit/Netzwerk/Port 465:** Die Verbindung vom Hostingserver zu smtp.web.de kann gesperrt, verzögert oder vom Anbieter abgelehnt sein. Ein funktionierendes privates E-Mail-Programm zu Hause beweist nicht die Erreichbarkeit vom Hostingserver. Hosting-/Anbieterfreigaben prüfen lassen. Die Korrektur beseitigt keine Firewall oder anbieterseitige Sperre und garantiert keine erfolgreiche Anmeldung.

**TLS-Fehler:** Sichere Verbindung konnte nicht bestätigt werden. Nicht auf unverschlüsselten Versand umstellen und keine Zertifikatsprüfung abschalten. Administration muss die Betriebsumgebung prüfen.

Passwörter, Codes und vollständige geheimnishaltige Protokolle niemals in Chat, Screenshots oder GitHub teilen.

## Direkter Versand ohne WEB.DE

Für den ausdrücklich gewünschten Sammelversand muss kein privates Postfach verbunden werden:

**E-Mail & Adressbuch → Neue E-Mail → Versandweg „Über Hauskreis · kein eigenes Postfach nötig“**. Beim Portalversand oben muss „Bereit“ stehen. Suchfilter löschen, Kontakte auswählen und die Vorschau prüfen. BCC, Portal-Absenderkopie, eigene Antwortadresse, Limits und Anbieterbedingungen bleiben wie in `PORTALVERSAND-FUER-ALLE.md` beschrieben.

Auch beim Portalversand gelten Domainfreigaben und Anbieterlimits. Eine Verbindung dieses Chats mit Gmail ist nicht die Portal-Mailkonfiguration.

## Ohne Terminal aktualisieren

1. Produktive Datenbank und Uploads regulär sichern.
2. **Hauskreis-Mailverbindung-Korrektur.zip** entpacken. Dieses kleine Update setzt die vollständig installierte Portalmail-Version `owner-portal-mail-1` voraus; genau diese wurde bei der öffentlichen Prüfung ausgeliefert.
3. Enthaltene Dateien im bestehenden Repository-Hauptverzeichnis ersetzen/ergänzen und Unterordner zusammenführen. Nicht die ZIP selbst hochladen, nichts vorher löschen.
4. Commit und Push abschließen, Deployment des neuen Commits abwarten. Danach abmelden, neu laden und erneut anmelden.
5. WEB.DE-Dialog prüfen: neue Statusmeldung, Wiederherstellung des Knopfs nach Fehler und zwei zusätzliche Hilfsknöpfe. Alternativ direkt den Portalversand nutzen.

Bei unklarem Ausgangsstand ist **Hauskreis-Mailverbindung-Gesamt.zip** die vollständige Quellfassung. Bei Browser-Dateilimit stattdessen alle drei Teile **Hauskreis-Mailverbindung-Teil-1.zip**, **Teil-2.zip** und **Teil-3.zip** dieser Veröffentlichung verwenden. Die vollständigen Teile enthalten je weniger als 100 Dateien. Nicht unterschiedliche Veröffentlichungen mischen.

**Behalten:** Datenbank, Nutzer, Freigaben, Stimmen, Dateien, Infobeiträge, DATA_DIR, SECRET_KEY, Railway-Volume und bestehende Resend-/SMTP-/OAuth- und übrige produktive Einstellungen. Keine erneute Einrichtung. Keine Datenbank wird ersetzt. Der neue isolierte Prüfer nutzt nur die bestehende Python-Laufzeit, keine neue externe Abhängigkeit.

## Prüfung und Status

351 Backendtests in 25 Suiten und alle 19 Chromium-Browserabläufe erneut bestanden. Zusätzliche Tests prüfen Prozess-Gesamtfrist, geheime Angaben nur über stdin, klassifizierte sichere Fehler, fehlende Speicherung nach Testtimeout, Inline-Fehler, geleertes Passwortfeld, wieder bedienbaren Knopf, Statusabfrage sowie die browserseitige 28-Sekunden-Grenze mit virtueller Uhr und Wechsel zum Portalversand. 320/390/768/1440-Pixel-Regressionen und keine erfassten JavaScript-/CSP-Fehler im erweiterten Lauf.

Alle Mailanbieter und Netzergebnisse waren simuliert. Keine realen WEB.DE-Zugänge oder Passwörter verwendet und keine echten E-Mails verschickt. Keine Produktivdaten geändert, kein Deployment, kein Docker-Neubau und kein Test auf physischen Mobilgeräten. Ein realer Betreiber-Verbindungstest nach Installation bleibt erforderlich; die konkrete bisherige Live-Netzursache ist noch nicht bewiesen.
