# E-Mail-Anbieter zentral als Admin einrichten

Programmstand `mail-setup-center-1`. Diese Anleitung ergänzt die geltende Trennung: zentrale Hauskreis-Adresse nur Admin; Eigentümer nutzen eigene private Postfächer. Noch nicht durch diese Lieferung live installiert oder tatsächlich bei Anbietern freigegeben.

## Gewünschte Anordnung

- Die obere Box **„Direkt über Hauskreis senden“** und der entsprechende Eigentümerhinweis wurden entfernt.
- Nur Admins sehen im Bereich **Neue E-Mail → Versandweg** weiterhin die zentrale Hauskreis-Adresse; deren lokale Bereitschaft steht klein bei der Absenderzeile. BCC-/Kopien-/Antwortadresshinweise bleiben vor dem tatsächlichen Versand sichtbar, damit keine Datenschutzinformation verloren geht.
- Die Administration erhält oben einen kompakten Einstieg **E-Mail-Einrichtung → Anbieter einrichten**, keine neue große Portalversand-Mitteilung.
- Ein Einrichtungsdialog hat drei Bereiche: **Google / Gmail**, **Outlook / Hotmail**, **WEB.DE**. Nur die Administration kann ihn öffnen und Anbieter-App-Daten bzw. den festen WEB.DE-Verbindungsweg speichern.
- Eigentümer sehen die private Postfachverbindung, das gemeinsame Adressbuch und den privaten Versandweg. Keine zentrale Portalversand-Auswahl, keine Einrichtung anderer Konten oder Anbieter-Apps.

## Was der Admin erledigt – und was nicht

Du bereitest die gemeinsame Portal-App und den sicheren Verbindungsweg vor. Bei Google und Microsoft musst du die App bei deinem Anbieter selbst registrieren und erforderliche Veröffentlichungs-/Zustimmungs-/Prüfschritte abschließen. Die Dialogknöpfe öffnen dafür die offiziellen Anbieterportale; sie führen keine externe Registrierung automatisch aus. Client-Daten speicherst du nur im geschützten Admin-Einrichtungsdialog.

Jeder Eigentümer bestätigt sein eigenes Google-/Microsoft-Konto einmal direkt beim Anbieter. Bei WEB.DE gibt jeder sein eigenes App-Passwort in der privaten Verbindung ein. Die Administration sammelt keine privaten Postfachpasswörter und kann persönliche Anbieterzustimmungen nicht stellvertretend erteilen. Eine erfolgreiche lokale Einrichtung ist keine Garantie für die externe Anbieterfreigabe oder Zustellbarkeit.

## Google / Gmail

1. **E-Mail & Adressbuch → Anbieter einrichten → Google / Gmail** öffnen.
2. **Google-Einrichtung öffnen** führt zur Google Cloud Console. Projekt wählen/anlegen, Gmail API aktivieren, passende externe Zielgruppe und OAuth-Zustimmung einrichten.
3. OAuth-Client als **Webanwendung** erstellen. Die im Hauskreis-Dialog angezeigte **Redirect-URI** mit **Adresse kopieren** übernehmen und exakt beim Anbieter hinterlegen. Falls der Browser die Zwischenablage blockiert, wird die Adresse zur manuellen Kopie markiert.
4. Berechtigungen für `openid`, `email`, `https://www.googleapis.com/auth/gmail.send` vorsehen. Kein Posteingangs-Lesezugriff. Erforderliche Google-Veröffentlichung/Verifizierung abschließen; ein Testmodus mit einzelnen Testnutzern ist keine Freigabe für alle Eigentümer.
5. Client-ID und neues Client-Geheimnis ausschließlich in diesem Dialog speichern. Kein privates Gmail-Passwort. Bereits gespeicherte Geheimnisse werden nicht angezeigt.
6. Der Dialog zeigt **App-Daten lokal gespeichert**, nicht eine erfundene Google-Erfolgsprüfung. Der Verbindungsknopf wird nach lokaler Einrichtung aktualisiert; die echte Anmeldung prüft Google anschließend selbst.
7. Jeder Eigentümer verbindet sein eigenes Gmail-Konto und bestätigt den Versandzugriff. Vor Sammelversand eine bewusst bestätigte Testmail an eine eigene erreichbare Adresse senden.

## Outlook / Hotmail

1. **Anbieter einrichten → Outlook / Hotmail → Microsoft-Registrierung öffnen**.
2. In Microsoft Entra eine Web-App registrieren, die **persönliche Microsoft-Konten** unterstützt. Die bestehende Implementierung ist nicht für beliebige Firmen-/Schulkonten bestimmt.
3. Angezeigte Redirect-URI exakt übernehmen. Delegierte Rechte `Mail.Send`, `User.Read` und `offline_access` konfigurieren, keine organisationsweite App-Mailberechtigung.
4. Client-ID und **Wert des Client-Geheimnisses**, nicht die Secret-ID, im Hauskreis-Dialog speichern. Ablaufdatum beim Anbieter im Blick behalten.
5. Jeder Eigentümer verbindet sein privates Microsoft-Konto selbst. App-Daten und HTTPS-Adresse allein garantieren keine Anbieterzustimmung.

## WEB.DE: „vom Portalserver nicht sicher erreichbar“ gezielt prüfen

Diese Meldung beweist kein falsches Passwort. Sie kann bereits bei DNS, TCP, TLS oder einer Anbieterantwort vor der eigentlichen Anmeldung entstehen. Der Verbindungspfad vom Hostingserver ist ein anderer als der eines Mailprogramms auf dem heimischen Computer.

1. **Anbieter einrichten → WEB.DE** öffnen.
2. Sicheren Verbindungsweg auswählen:
   - `smtp.web.de · Port 465 · direktes TLS`, oder
   - `smtp.web.de · Port 587 · verpflichtendes STARTTLS`.
3. **Erreichbarkeit prüfen** drücken. Der isolierte Test prüft den festen WEB.DE-Server vom Portalserver aus, ohne private Zugangsdaten, ohne Anmeldung und ohne Versand.
4. Das Ergebnis unterscheidet unter anderem DNS-Fehler, nicht bestätigtes TLS, Netz-/SMTP-Fehler und Zeitüberschreitung. Der Test endet spätestens nach 18 Sekunden Testlaufzeit; im Browser endet das Warten nach 28 Sekunden. Warteschlangen-/Startzeit kann hinzukommen. Der letzte Test wird mit Zeitpunkt und geprüftem Modus nur für Admins gespeichert.
5. Bei einem gescheiterten 465-Test kann gezielt **587/STARTTLS** getestet werden. Kein automatischer Wechsel und kein unsicherer Port. Die beiden sicheren Modi entsprechen den offiziellen WEB.DE-Serverdaten.
6. Den gewünschten Weg mit **Verbindungsweg speichern** für **neue private Verbindungen** übernehmen. Das Prüfen allein speichert keine Auswahl. Ein gespeicherter Weg ist auch kein Erreichbarkeitsnachweis.
7. Bereits vorhandene WEB.DE-Verbindungen behalten ihren bei der Einrichtung gespeicherten Modus. Zum Wechseln muss die jeweilige Person die private Verbindung trennen und neu verbinden. Altverbindungen ohne Modusmerkmal bleiben bei 465/TLS. Keine Passwörter werden dadurch gemeinsam genutzt oder an andere Konten übertragen.
8. Der Eigentümer erlaubt externe Mailprogramme in seinem WEB.DE-Konto, erstellt ein eigenes App-Passwort und verbindet sein Postfach einmal selbst. Die Hilfeknöpfe öffnen die offiziellen Anleitungen. Das Portal liest weiterhin keinen Posteingang.

**Wenn beide sicheren Ports nicht erreichbar sind:** Hosting-/Anbieterfreigaben prüfen lassen. Eine kostenlose oder andere Hostingstufe kann andere ausgehende Verbindungen erlauben, das ist aber anhand des eigenen Vertrags und Anbieterstatus zu prüfen; dieses Update macht keine Tarifzusage. Die Software kann keine Firewall aufheben. Gmail/Microsoft versenden über HTTPS und sind getrennt von WEB.DE-SMTP einzurichten.

**Wenn der Netztest klappt, aber die Anmeldung scheitert:** Eigene WEB.DE-Adresse, App-Passwort und Freigabe für externe Programme prüfen. Ein erfolgreicher SMTP-/TLS-Test bestätigt nur die Erreichbarkeit, weder Passwort noch Zustellung. Zertifikatsprüfungen oder STARTTLS werden bei Fehlern nicht abgeschaltet.

## Datenschutz und Sicherheit

Die neuen Adminrouten sind authentifiziert, adminbeschränkt und CSRF-geschützt. Es können nur zwei feste WEB.DE-Modi gewählt werden, kein beliebiger Host oder unverschlüsselter Port. Netzwerkprüfungen sind begrenzt und erzeugen nur sichere Statusmeldungen. Keine Zugangsdaten in Prozessargumenten, Dateien oder Ausgaben. Testprozesse werden nach Timeout beendet und abgewartet. Beim TLS-Fehler wird weder angemeldet noch auf Klartext zurückgefallen.

Der letzte WEB.DE-Netztest speichert lediglich Status, sicheren Hinweis, festen Host/Port, Modus und Zeitpunkt in den bestehenden Einstellungen. Eigentümer erhalten nur den gewählten Modus, keine Admin-Testhistorie. Provider-App-Geheimnisse und persönliche Verbindungsdaten bleiben wie bisher verschlüsselt; Statusmeldungen sind keine Ende-zu-Ende-Verschlüsselung oder Schadsoftwareprüfung.

Der zentrale Hauskreis-Versand bleibt ausschließlich bei Admins, einschließlich serverseitiger Sperre alter Eigentümer-Portalvorschauen. Die bisherige Vorschau, BCC, ausdrücklich erklärte Kopie an die Portaladresse, eigene Antwortadresse, Versandlimits und keine automatische Wiederholung unklarer/teilweiser Übergaben bleiben unverändert.

## Installation ohne Terminal

**Hauskreis-Mail-Einrichtung-Korrektur.zip** ist kumulativ ab der früheren vollständigen Portalmail-Fassung `owner-portal-mail-1`. Adminbeschränkung, WEB.DE-Zeitlimits und diese neue Einrichtung sind enthalten. Die zwischenzeitlichen Korrekturen müssen nicht einzeln davor eingespielt werden.

1. Datenbank und Uploads regulär sichern.
2. ZIP vollständig entpacken. Den enthaltenen Dateieninhalt im bestehenden Repository-Hauptordner ersetzen/ergänzen, Unterordner zusammenführen. Nicht die ZIP oder den umschließenden Ordner hochladen, keine bestehenden Ordner vorher löschen.
3. Commit und Push des vollständigen Updates abschließen; Deployment des neuesten Commits abwarten.
4. Abmelden, Seite neu laden und als Admin erneut anmelden. **E-Mail & Adressbuch → Anbieter einrichten** prüfen. Oben keine „Direkt über Hauskreis senden“-Box; zentraler Versand nur im Adminformular.
5. Anbieter im Dialog bewusst vorbereiten und testen. Die Installation allein erstellt keine Google-/Microsoft-App und bestätigt keine privaten Konten.

Bei älterem/unklarem Ausgangsstand **Hauskreis-Mail-Einrichtung-Gesamt.zip** oder alle drei vollständigen Teile **Teil-1**, **Teil-2**, **Teil-3** derselben Veröffentlichung verwenden. Jeder Teil enthält weniger als 100 Dateien. Veröffentlichungen nicht mischen.

**Behalten:** Konten, Freigaben, Adressbuch, Datenbank, Dateien, Stimmen, Infobeiträge, private OAuth-/WEB.DE-Verbindungen, Railway-Volume, DATA_DIR, SECRET_KEY, Resend-/SMTP-/OAuth-Konfiguration und übrige produktive Variablen. Keine neue Registrierung, keine neue Datenbank, kein Terminalsetup. Neue WEB.DE-Auswahl wird in bestehender Einstellungstabelle gespeichert.

## Prüfung und Grenzen

362 Backendtests in 26 Suiten und alle 19 Chromium-Browserabläufe bestanden. Neue Prüfungen decken feste sichere Modi, Admin-/CSRF-Schutz, private WEB.DE-Verbindungen mit gespeichertem STARTTLS-Modus, TLS vor Anmeldung/Versand, DNS-/Timeoutdiagnose, Netzwerkprüfung ohne Login/Versand, Zugriffsprüfung nach Netztest und Sichtbarkeit der Admin-Testhistorie ab. Browser prüft entfernte Portal-Box, Admin-Einrichtung, Google-App-Speicherung mit geleertem Geheimnisfeld, Microsoft-Hinweise, WEB.DE-Diagnose/Moduswahl sowie weiterhin zentralen Adminversand und Eigentümer-Privatversand. 320/390/768/1440 Pixel regressionsgeprüft, kein erfasster JavaScript-/CSP-Fehler im erweiterten Lauf.

Alle Anbieter und Netzergebnisse in den Tests waren simuliert. Keine reale Google-/Microsoft-App registriert, kein WEB.DE-Passwort verwendet, kein Live-Porttest mit privaten Daten und keine E-Mail verschickt. Kein Produktivdatenzugriff oder Deployment, kein Docker-Neubau und keine physischen Handys getestet. Hostingfreigabe, echte Anbieterprüfung, Rechtstexte und Zustellbarkeit bleiben Betreiberaufgaben.

## Offizielle Hilfen

- Google OAuth-Webanwendung: https://developers.google.com/identity/protocols/oauth2/web-server
- Microsoft-App registrieren: https://learn.microsoft.com/en-us/entra/identity-platform/quickstart-register-app
- WEB.DE externe Programme erlauben: https://hilfe.web.de/pop-imap/einschalten.html
- WEB.DE SMTP-Serverdaten mit 587/STARTTLS und alternativ 465/TLS: https://hilfe.web.de/pop-imap/pop3/serverdaten.html
