# Zentrale Portaladresse nur für Admins – Google-Anbindung erklären

**Aktuelle Bedienung:** [Anbieter zentral einrichten](MAIL-ANBIETER-ZENTRAL-EINRICHTEN.md). Seit `mail-setup-center-1` ist die obere Portalversand-Box entfernt; zentraler Versand bleibt nur im Admin-Sendeformular. Die Provider-Einrichtung erfolgt jetzt unter **Anbieter einrichten**. Die folgenden Berechtigungsregeln gelten weiterhin.

Vorheriger Programmstand `admin-portal-google-1`. Diese aktuelle Berechtigungsentscheidung ersetzt ausdrücklich die frühere Freigabe des Portalversands für alle Eigentümer. Kein bereits ausgeführtes Live-Deployment und keine Google-Cloud-Einrichtung durch diese Lieferung.

## Endgültige Mailrechte dieses Updates

| Funktion | Administration | Freigeschaltete Eigentümer | Eingeschränkte Hausverwaltung / Gäste |
|---|---|---|---|
| Gemeinsames Adressbuch lesen und Empfänger auswählen | Ja | Ja | Nein |
| Über zentrale Hauskreis-Adresse senden | **Ja** | **Nein** | Nein |
| Mit eigenem verbundenem Gmail-/Hotmail-/WEB.DE-Postfach senden | Ja | Ja | Nein |
| Zentrales Adressbuch und Anbieter-App einrichten | Ja | Nein | Nein |

Der zentrale Versand wird nicht nur in der Eigentümer-Oberfläche entfernt. Der Server verweigert sowohl neue Eigentümer-Vorschauen für diesen Versandweg als auch das Bestätigen noch offener Eigentümer-Portalvorschauen aus einer früheren Fassung. Ein Rollenwechsel von Admin zu Eigentümer beendet ebenfalls die zentrale Versandberechtigung. Bereits an Anbieter übergebene Nachrichten oder Empfängerkopien lassen sich nicht zurückrufen. Eigentümer sehen weiterhin eigene historische Statusvermerke, erhalten dadurch aber keine erneute Versandberechtigung.

Im Eigentümerbereich steht nur der private Versandweg zur Verfügung. Ohne verbundenes eigenes Postfach bleibt dessen Versandknopf deaktiviert. Im Adminbereich stehen weiterhin zentraler Portalversand und optional der eigene private Versandweg zur Wahl. Das gemeinsame Adressbuch bleibt für freigeschaltete Eigentümer offen, seine zentrale Pflege bleibt Admins vorbehalten.

Bestehende Sicherheitscodes, Rollen-/Kontofreigaben, Mailkontakte, gespeicherte private Verbindungen, Nachrichtenhistorie und die übrigen bisherigen Rechte bleiben erhalten.

## Warum Gmail nicht wählbar ist

Die App aktiviert Gmail erst, wenn serverseitig eine Google-Anbieter-App hinterlegt ist und die Website eine passende HTTPS-PUBLIC_URL hat. Eine Gmail-Adresse allein, eine funktionierende Resend-Sicherheitsmail oder die Gmail-Verbindung dieses Chats reicht dafür nicht aus.

Die Oberfläche zeigt jetzt neben dem deaktivierten Gmail-/Hotmail-Knopf den konkreten lokalen Einrichtungsgrund an:
- **Anbieter-App noch nicht eingerichtet:** Client-ID und App-Geheimnis fehlen in der Hauskreis-Anbietereinrichtung.
- **PUBLIC_URL ungültig:** Die Betreiberadresse muss korrekt als HTTPS-Adresse der Website hinterlegt sein.

Auch nach dem Speichern dieser Angaben können Google-Veröffentlichung, Testnutzer, Zustimmung, Domain-/App-Prüfung oder falsche Rücksprungadresse den echten Anbieterzugang noch verhindern. Die Bereitschaftsanzeige ist kein Nachweis einer Google-Freigabe für alle Eigentümer. Keine Warnungen durch unsichere Umgehungen übergehen.

## Google einmalig durch den Betreiber einrichten

Die Schritte erfolgen auf deinem eigenen Computer in deinem eigenen Google-Cloud-Projekt. Niemals Client-Geheimnis, Passwörter oder Sicherheitscodes in den Chat, Screenshots, E-Mail oder GitHub kopieren.

1. Google Cloud Console öffnen und das für Hauskreis vorgesehene Projekt wählen bzw. ein eigenes Projekt erstellen. **Gmail API aktivieren.**
2. In **Google Auth Platform** die App konfigurieren: Betreiberkontakt, Hauskreis-Startseite, Datenschutzhinweise und passende eigene Domain. Für normale private Gmail-Konten wird eine externe Zielgruppe benötigt.
3. Für die App die benötigten Berechtigungen zur Identität und zum Versand konfigurieren: `openid`, `email`, `https://www.googleapis.com/auth/gmail.send`. Kein Posteingangs-Lesezugriff wird von dieser Anwendung verlangt. Erforderliche Google-Veröffentlichungs-/Prüfprozesse für sensible Versandberechtigungen abschließen. Ein Testmodus ist keine allgemeine Freigabe für alle Eigentümer; dort müssen berechtigte Testnutzer ausdrücklich eingetragen werden, und Freigaben können zeitlich beschränkt sein.
4. Einen OAuth-Client vom Typ **Webanwendung** anlegen, nicht Desktop-App oder Android-App.
5. Die **exakte Rücksprungadresse aus der Hauskreis-Oberfläche** als autorisierte Redirect-URI hinterlegen. Bei unveränderter öffentlicher Domain lautet sie: `https://www.hauskreis-24.de/api/mailbox/oauth/google/callback`. Protokoll, www und Pfad müssen exakt übereinstimmen.
6. Als Hauskreis-Admin **E-Mail & Adressbuch → Administration · Adressbuch und Anbieter einrichten → Portal-Freigabe für Gmail und Hotmail → Google / Gmail** öffnen.
7. Google-Client-ID und das zugehörige Client-Geheimnis ausschließlich dort eingeben und speichern. Das ist eine Anbieter-App-Konfiguration, kein persönliches Gmail-Passwort. Die Anzeige der Rücksprungadresse kommt aus der vorhandenen PUBLIC_URL; diese nur korrigieren, wenn sie tatsächlich falsch ist, sonst produktive Einstellungen behalten.
8. Danach verbindet jeder Eigentümer sein eigenes Postfach über **Gmail verbinden**, meldet sich direkt bei Google an und bestätigt die Zugriffsberechtigung. Die Administration meldet nicht stellvertretend alle privaten Postfächer an.
9. Im Versandformular **Über mein eigenes verbundenes Postfach** wählen. Zuerst an eine bewusst ausgewählte eigene Testadresse senden, dann gegebenenfalls mehrere Empfänger wählen. Anbieterannahme ist keine Zustellbestätigung.

Google kann Bezeichnungen und Freigabeprozesse ändern. Eine konkrete Google-Fehlermeldung ist anhand des eigenen Projekts zu prüfen, ohne Geheimnisse zu veröffentlichen. Dieses Update kann die manuelle Anbieterregistrierung und Google-Freigabe nicht ersetzen.

## Zentrales Senden als Admin

**E-Mail & Adressbuch → Neue E-Mail → Über Hauskreis · nur Administration**. Oben muss der zentrale Maildienst als bereit erscheinen. Suchfilter löschen, Kontakte auswählen, Betreff/Nachricht/Anhänge prüfen und bewusst bestätigen.

Absender ist MAIL_FROM. Eigener Name und hinterlegte Antwortadresse werden den ausgewählten Kontakten bekanntgegeben. Die Nachricht bleibt als Eigentümer-/Portalnachricht gekennzeichnet und wird nicht automatisch als offizielle Verwaltungsmitteilung ausgegeben. Kontakte stehen in BCC; die Portaladresse erhält je Gruppe eine Kopie einschließlich Anhängen. Ab 50 gewählten Kontakten wird in Gruppen mit höchstens 49 aufgeteilt. Bei Teilannahme oder unklarem Ergebnis nicht erneut senden, sondern Anbieterstatus prüfen. Kein Posteingang in Hauskreis.

Bisherige Grenzen bleiben: höchstens 100 Kontakte, 10 Anhänge und insgesamt 2,5 MB pro Auftrag; 5 zentrale Aufträge/Stunde und 20/24 Stunden je Admin, zusätzlich gemeinsame Portal-/Anbieterlimits. Das ist kein garantierter Tarif- oder Kostenrahmen. Kontaktweitergabe, Portal-Kopien, Maildienst, Datenschutzinformation, rechtliche Grundlage und Anbieterbudget müssen durch den Betreiber geprüft werden. Der separate Not-Aus `PORTAL_MAIL_ENABLED=0` bleibt vorhanden; Sicherheitsmails und private Verbindungen werden dadurch nicht abgeschaltet.

## WEB.DE bleibt korrigiert

Der WEB.DE-Test behält die 18-Sekunden-Gesamtfrist und die zusätzliche 28-Sekunden-Browsergrenze, dauerhafte Inline-Fehler und Statusabfrage. Nur Admins erhalten im Dialog einen Wechselknopf zum zentralen Portalversand. Eigentümer müssen bei privatem Verbindungsproblem den eigenen Anbieter oder die Administration kontaktieren. Eine gesperrte SMTP-Verbindung beim Hosting wird nicht durch die UI-Korrektur aufgehoben.

## Installation ohne Terminal

**Hauskreis-Adminmail-Google-Korrektur.zip** ist ein Änderungsupdate ab der bereits gelieferten Portalmail-Fassung `owner-portal-mail-1`. Die WEB.DE-Korrektur ist mit enthalten; sie muss nicht separat davor installiert werden.

1. Datenbank und Uploads regulär sichern.
2. ZIP vollständig entpacken. Enthaltene Dateien im vorhandenen Repository-Hauptordner ersetzen/ergänzen und Unterordner zusammenführen. Nicht die ZIP oder den umschließenden Ordner hochladen, keine bestehenden Ordner vorher löschen.
3. Commit/Push abschließen und Deployment des neuesten Commits abwarten.
4. Abmelden, neu laden und neu anmelden. Admin darf den zentralen Versand sehen, Eigentümer nicht. Eigentümer sehen gegebenenfalls den lokalen Einrichtungsgrund für den grauen Gmail-Knopf.

Bei älterem/unklarem Ausgangsstand **Hauskreis-Adminmail-Google-Gesamt.zip** oder alle drei Teile **Teil-1**, **Teil-2**, **Teil-3** derselben Veröffentlichung verwenden. Jeder vollständige Teil enthält weniger als 100 Dateien. Keine Veröffentlichungen mischen.

**Behalten:** bestehende Datenbank, Konten, Adressbuch, Uploads, Stimmen, Infobeiträge, private Verbindungen, Railway-Volume, DATA_DIR, SECRET_KEY, Resend-/SMTP-/OAuth-Einstellungen und übrige produktive Variablen. Keine neuen Eigentümerkonten und keine neue Registrierung. Die Google-App wird ausschließlich durch die explizite einmalige Einrichtung hinterlegt, nicht durch eine neue Datenbank.

## Prüfung und Status

353 Backendtests in 25 Suiten sowie alle 19 Chromium-Browserabläufe bestanden. Zusätzlich geprüft: Eigentümer-Adressenliste unverändert nutzbar, zentrale Bereitschaft für Eigentümer gesperrt, zentrale Auswahl fehlt, private Verbindung bleibt möglich, frühere Portalvorschau nach Admin-Rollenentzug abgewiesen, Admin kann zentral senden, Google-Einrichtungsgründe und nur administratives Hinterlegen der Anbieter-App. Die WEB.DE-Timeout-/Status-/Fehlerprüfungen bleiben enthalten. Keine erfassten JavaScript-/CSP-Fehler im erweiterten Browserlauf, 320/390/768/1440 Pixel regressionsgeprüft.

Alle Mailanbieter waren simuliert. Keine echte Google-App registriert, keine echten Zugangsdaten eingegeben, keine E-Mail verschickt, kein Produktivdatenzugriff und kein Deployment. Keine physischen Handys oder Docker-Neubauten getestet. Reale Google-Freigaben und Zustellbarkeit bleiben nach Einrichtung durch den Betreiber zu prüfen. Rechtstexte sind aktualisierte Entwürfe und benötigen Betreiberprüfung.
