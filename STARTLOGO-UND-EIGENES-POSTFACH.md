# Startlogo, gemeinsames Adressbuch und eigenes E-Mail-Postfach

Stand: 01.12.2026 · Release `header-community-2`. Aufbauend auf dem vollständigen Premium-Feinschliff. Programmupdate, kein bereits ausgeführtes Live-Deployment. Keine echten Nachrichten oder Verbindungen wurden für diese Veröffentlichung ausgelöst.

## 1. Ohne Terminal aktualisieren

1. Vorhandene Datenbank und Uploadspeicher über das bestehende Sicherungsverfahren sichern.
2. **Teil 1 und Teil 2 dieser Veröffentlichung** entpacken. Alternativ Gesamtarchiv verwenden, wenn kein Uploadlimit besteht.
3. Inhalte beider Teile ins bestehende Repository-Hauptverzeichnis hochladen, gleichnamige Programmdateien ersetzen und Ordner zusammenführen. Nicht die ZIPs hochladen. Beide Teile können Dateien im Hauptverzeichnis enthalten. Versteckten Ordner `.github` mit übernehmen.
4. Den vorhandenen Deployment-Ablauf abwarten. `Dockerfile`, `requirements.txt`, neue Module und Assets vollständig übernehmen; keine manuelle Datenbankmigration nötig.
5. Website neu laden, gegebenenfalls Browsercache der Seite leeren. Beim Start erscheint das eigene Hauskreis-Logo, kein fremdes Lieferdienst-Logo. Reduzierte Bewegung wird berücksichtigt.

**Unverändert erhalten:** Datenbank, Uploads, Railway-Volume, `DATA_DIR`, `SECRET_KEY`, `PUBLIC_URL`, `APP_PREVIEW=0`, `TRUST_PROXY=1`, vorhandene Resend-/Mail- und sonstige Produktionsvariablen. Das Paket enthält keine produktiven Datenbank-, Passwort- oder Originaldokumentdateien. `SECRET_KEY` wird auch für die Postfachverschlüsselung gebraucht: nicht ändern/verwerfen. Wiederherstellung nur mit passender Datenbank und Schlüssel.

Sechs Tabellen werden additiv angelegt: `mail_book`, `mailbox_preferences`, `mailbox_clients`, `mailboxes`, `mailbox_oauth`, `mailbox_previews`; zwei Löschtrigger ergänzen Konto-/Parteientfernung. Bestehende Zugänge, Stimmrechte, Dokumente und Hausverwaltungsfreigaben werden nicht neu angelegt oder umgestellt. Verwaltung bleibt auf eigene PDF-Rechnungseinreichungen und eigenen Status beschränkt.

## 2. Private Adressliste importieren und freigeben

Die separat gelieferte **PRIVAT-Adressbuch-aus-PDF-Pruefen.csv** gehört **nicht in GitHub, in Programmarchive oder ins öffentliche Dateiverzeichnis**. Lokal vertraulich speichern und nur über die geschützte Importfunktion verwenden.

1. Als Administration **Zugangsschutz → E-Mail & Adressbuch** öffnen; den Verwaltungsabschnitt aufklappen.
2. Private CSV auswählen und Vorschau prüfen. Gleiche Partei kann mehrere Adressen haben; es wird keine Adresse automatisch zur Anmeldeadresse.
3. Quelle, Zuständigkeit und Offenlegungsberechtigung prüfen. In der Quelle gestrichene Einträge sind markiert und benötigen eine **zusätzliche bewusste Bestätigung**. Lesbarkeit belegt nicht, dass eine alte Adresse noch gültig ist.
4. Import bestätigen. Das Adressbuch ist entsprechend der ausdrücklichen Betreiberentscheidung für alle freigeschalteten Eigentümer geöffnet; kein zusätzlicher Sichtbarkeitsschalter.
5. Alle freigeschalteten Eigentümerkonten können das gemeinsame Adressbuch unter **E-Mail & Adressbuch** sehen und Empfänger auswählen. Gäste und eingeschränkte Hausverwaltung nicht.

Die Administration kann einzelne Adressen über **Bearbeiten**, **Entfernen** oder **Neue Adresse prüfen** pflegen. Änderungen betreffen nur das Adressbuch, nicht Login, Konten oder Stimmrecht. Zuordnung zu einer bestehenden Partei erfolgt nur bei eindeutig übereinstimmenden Einheitenkennungen. Nicht zugeordnete Kontakte müssen bei Eigentümerwechsel zusätzlich manuell überprüft werden.

## 3. Gmail einmalig durch Betreiber vorbereiten

Das ist eine echte Anbieteranbindung, kein `mailto` und keine Nutzung der Gmail-Verbindung dieses Chats. Für OAuth ist eine einmalige Registrierung der Hauskreis-Webanwendung durch den Betreiber erforderlich, vollständig über die Anbieter-Weboberfläche:

1. In Google Cloud ein Projekt auswählen/anlegen und **Gmail API aktivieren**.
2. Google Auth Platform / OAuth-Zustimmungsbildschirm konfigurieren: Betreiber, verifizierte eigene Domain, Startseite, Datenschutz und Kontakt. Für private Gmail-Konten passende externe Zielgruppe wählen.
3. Berechtigungen: `openid`, `email`, `https://www.googleapis.com/auth/gmail.send`. Kein Posteingangslesezugriff nötig. `gmail.send` ist ein sensibler Scope; erforderliche Veröffentlichung/Verifizierung bei Google abschließen. Ein Testmodus mit einzelnen Testnutzern ist keine Freigabe für alle Eigentümer; Testzugänge können erneute Zustimmung erfordern.
4. OAuth-Clienttyp **Webanwendung** erstellen. Die in Hauskreis angezeigte Rücksprungadresse exakt als autorisierte Redirect-URI eintragen. Bei unveränderter Domain: `https://www.hauskreis-24.de/api/mailbox/oauth/google/callback`.
5. In Hauskreis im Verwaltungsabschnitt Google-Client-ID und Client-Secret speichern. Nur dort eingeben, nicht im Chat/GitHub teilen.

Danach verbindet jeder Eigentümer sein eigenes Konto über **Gmail verbinden** und bestätigt bei Google den Zugriff. Die Administration verbindet nicht stellvertretend sämtliche privaten Konten.

## 4. Hotmail / Outlook.com einmalig vorbereiten

1. In Microsoft Entra **App-Registrierungen** eine Webanwendung registrieren, die **persönliche Microsoft-Konten** unterstützt. Die Implementierung nutzt den `consumers`-Endpunkt, nicht Organisationspostfächer.
2. Plattform **Web** (nicht SPA) mit exakt angezeigter Redirect-URI: bei unveränderter Domain `https://www.hauskreis-24.de/api/mailbox/oauth/microsoft/callback`.
3. Delegierte Microsoft-Graph-Berechtigungen `Mail.Send`, `User.Read` sowie `offline_access` für erneuerbaren Zugriff verwenden. Keine anwendungsweite Mail.Send-Berechtigung und kein Mail.Read erforderlich.
4. Client-Secret erstellen, dessen **Wert** (nicht Secret-ID) und Anwendungs-/Client-ID im Hauskreis-Verwaltungsabschnitt hinterlegen. Ablaufdatum überwachen, rechtzeitig erneuern.
5. Jeder Eigentümer meldet sich über **Hotmail / Outlook verbinden** selbst bei Microsoft an und stimmt zu.

Versand erfolgt über Microsoft Graph, nicht über unsichere SMTP-Basisanmeldung. Konto-, Anbieter- und Versandlimits gelten weiter.

## 5. WEB.DE pro Benutzer verbinden

1. Im eigenen WEB.DE-Konto unter **Account verwalten → Login & Sicherheit → App-Passwörter (für externe Apps)** ein eigenes Passwort z. B. „Hauskreis“ erzeugen. Nicht das normale Konto-Hauptpasswort verwenden oder hier im Chat mitteilen.
2. Falls WEB.DE es verlangt, externe Mailprogramme in den Postfacheinstellungen freigeben.
3. In Hauskreis **WEB.DE verbinden**: vollständige eigene `@web.de`-Adresse, App-Passwort und Bestätigung eingeben. Die App prüft die Anmeldung, versendet dabei aber keine Nachricht.
4. Fester Server `smtp.web.de`, Port 465 mit TLS und Zertifikatsprüfung. Keine frei einstellbaren SMTP-Hosts. Der Hosting-Anbieter muss ausgehende Verbindungen auf diesem Port erlauben; andernfalls erscheint ein Fehler.

Die App verwendet nur Versand, liest weder IMAP noch Posteingang. Ein WEB.DE-App-Passwort kann beim Anbieter weitergehende Rechte besitzen; die Software macht daraus keine technisch eingeschränkte OAuth-Berechtigung.

## 6. Nachricht und Anhänge bewusst senden

- Empfänger suchen und auswählen. **Alle sichtbaren auswählen** bezieht sich auf den aktuellen Suchfilter; Auswahl leeren setzt sie zurück. Mehrere Adressen derselben Partei bleiben auswählbar, identische E-Mail-Adressen werden für den Versand zusammengefasst.
- Betreff, Nachricht und Dateien ergänzen. Bis zu **100 ausgewählte Kontakte**, **10 Anhänge**, zusammen **2.500.000 Byte**. Zulässig: PDF, PNG, JPG/JPEG, TXT, DOCX, XLSX. Einfache Format-/Signaturprüfung, **kein Virenscanner**.
- Dateien lassen sich vor der Prüfung wieder entfernen. Anhänge werden nicht als gemeinsame Dokumente veröffentlicht.
- **Empfänger & Anhänge prüfen**, danach die endgültige Versandbestätigung setzen. Keine Nachricht beim bloßen Auswählen, Verbinden oder Prüfen.
- Empfänger gehen per **BCC**; bei Google/Microsoft steht der eigene Absender zusätzlich im An-Feld und kann deshalb eine eigene Kopie erhalten. WEB.DE erhält nur die ausgewählten Adressen im Versandumschlag.
- **Vom Anbieter angenommen** ist keine Zustellbestätigung. Bei unklarem Status im persönlichen Postfach prüfen; kein automatischer Neuversand. Ein bereits verarbeiteter Auftrag wird nicht erneut abgeschickt. Eine schon laufende Anbieterübergabe lässt sich durch Trennen nicht sicher zurückholen.
- Antworten kommen ins eigene Postfach. Hauskreis zeigt keinen Posteingang. Für WEB.DE wird keine zusätzliche IMAP-Kopie im Gesendet-Ordner erzeugt; Anbieter können Nachrichten unterschiedlich ablegen.

## 7. Datenschutz, Aufbewahrung und Betrieb

Sichtbarkeit gilt für alle geprüften Eigentümerkonten und Administration, nicht öffentlich. Kontaktweitergabe, Rechtsgrundlage, Informationspflichten und aktuelle Zuständigkeit muss der Betreiber prüfen; die Importbestätigung ersetzt keine rechtliche Prüfung.

OAuth-Token, Client-Secrets, WEB.DE-App-Passwörter und serverseitige Nachrichtenvorschauen werden mit einem aus dem bestehenden `SECRET_KEY` abgeleiteten Schlüssel verschlüsselt. Im UI erscheinen keine gespeicherten Geheimnisse. Das ist keine Ende-zu-Ende-Verschlüsselung: technisch befugter Server-/Schlüsselzugriff kann Inhalte entschlüsseln. Ausgehende Nachrichten und Anhänge werden dem gewählten Anbieter übergeben; Empfänger können Kopien speichern.

OAuth-Zustand ist browser-/nutzergebunden, einmalig und 10 Minuten gültig (PKCE). Vorschauen laufen nach 30 Minuten ab. Inhalte werden nach abgeschlossenem Versandversuch gelöscht, abgelaufene Vorschauen bei folgenden Mailbox-Aufrufen bereinigt. Ohne spätere Nutzung verbleiben verschlüsselte, nicht mehr versendbare Daten bis zur Bereinigung: Betreiber muss das regelmäßige Lösch-/Backupkonzept berücksichtigen. Ergebnisvermerke ohne Betreff/Nachricht/Empfängerliste bleiben für den eigenen Statusverlauf gespeichert; zusätzliche betriebliche Löschfristen festlegen.

**Verbindung trennen** entfernt die lokale Verbindung, offene eigene Versandentwürfe und OAuth-Zustände. Anbieterfreigabe/App-Passwort bei Bedarf zusätzlich bei Google/Microsoft/WEB.DE widerrufen. Kontoentfernung löscht sofort dessen Postfachdaten/Vorschauen/OAuth-Zustände. Partei entfernen entfernt diese Daten ihrer Konten und eindeutig verknüpfte Adressbucheinträge; historische Dokumente bleiben geschützt erhalten. Externe Kopien und Backups sind gesondert zu behandeln.

Adressbuchimport ist keine Kontenerstellung, Aktivierung, Einladung oder Änderung der Anmelde-E-Mail. Vorhandener Portalversand/Resend bleibt für Sicherheitscodes und die bisherige administrative Funktion bestehen; das persönliche Postfach ist davon getrennt. Im öffentlichen `APP_PREVIEW` sind echte Verbindungen, private Importe und Versand serverseitig gesperrt.

## Offizielle Anbieterquellen

Am 01.12.2026 für diese Implementierung geprüft:
- Google, Gmail-Berechtigungen: https://developers.google.com/workspace/gmail/api/auth/scopes
- Google, Webserver-OAuth: https://developers.google.com/identity/protocols/oauth2/web-server
- Microsoft Graph, persönliche Konten / Mail.Send / Annahme ist nicht Zustellung: https://learn.microsoft.com/en-us/graph/api/user-sendmail?view=graph-rest-1.0
- Microsoft, Authorization Code mit PKCE: https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-auth-code-flow
- WEB.DE, SMTP inklusive alternativem TLS-Port 465: https://hilfe.web.de/pop-imap/imap/imap-serverdaten.html
- WEB.DE, App-Passwort statt Hauptpasswort: https://hilfe.web.de/sicherheit/2fa/anwendungsspezifisches-passwort.html

## Prüfgrenze

Synthetische Backend- und Chromium-Prüfungen mit simulierten Anbieterantworten prüfen Berechtigungen, Import, Verschlüsselung, OAuth-Zustand, Anhänge, Vorschau, Einmalversand und mobile Darstellung. **Keine Live-OAuth-Freigabe, SMTP-Erreichbarkeit des Produktionshostings, echte Zustellung oder physische Mobilgeräte wurden getestet.** Nach Einrichtung zunächst an eine selbst kontrollierte Testadresse mit unkritischem Inhalt senden und prüfen. Keine Erfolgsgarantie für noch nicht registrierte/freigegebene Anbieter-Apps.
