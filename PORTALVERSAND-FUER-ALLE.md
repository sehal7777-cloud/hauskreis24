> **Überholt:** Die Freigabe für alle Eigentümer wurde ausdrücklich zurückgenommen. Seit `admin-portal-google-1` darf nur die Administration über die zentrale Portaladresse senden. Eigentümer verwenden eigene Postfächer. Aktuelle Anleitung: [ADMIN-PORTALMAIL-UND-GOOGLE.md](ADMIN-PORTALMAIL-UND-GOOGLE.md). Die folgende frühere Anleitung ist kein aktueller Berechtigungsnachweis.

# E-Mail für alle freigeschalteten Eigentümer – ohne privates Postfach

Programmstand `owner-portal-mail-1`. Echte Programm-Erweiterung des bestehenden Hauskreis, keine Premium-Designvorschau. Noch nicht durch diese Lieferung live installiert oder mit echten Empfängern getestet.

## Was jetzt möglich ist

Alle freigeschalteten Eigentümer und die Administration können über den bereits vorhandenen Portal-Maildienst an ausgewählte Kontakte oder alle veröffentlichten Kontakte schreiben. Dafür ist weder Gmail-/Microsoft-OAuth noch ein WEB.DE-App-Passwort nötig. Gäste und die eingeschränkte Hausverwaltung erhalten dadurch keinen Versandzugang.

Es gibt keine künstliche Bereitschaft: Der Bereich zeigt **Bereit** nur, wenn die vorhandene serverseitige Mailkonfiguration einschließlich Freigabeschalter vollständig erscheint. Ob der Anbieter die Domain, den Empfängerkreis und das Konto tatsächlich für diesen Versand akzeptiert, kann erst eine reale, bewusst ausgelöste Mailübergabe zeigen. Domainverifizierung, Anbieterbeschränkungen, Kontingente und etwaige Kosten werden nicht durch ein Programmupdate aufgehoben.

Die bisherigen privaten Verbindungen bleiben als alternative Versandart erhalten. Sicherheitscodes und Passwort-Rücksetzung nutzen unverändert ihren bisherigen Versandpfad.

## So schreibt ein Eigentümer an alle

1. Normal auf der echten Website anmelden.
2. **E-Mail & Adressbuch** öffnen. Oben muss beim Portalversand **Bereit** stehen.
3. Im Suchfeld einen eventuell vorhandenen Filter löschen. **Alle sichtbaren auswählen** anklicken. Die angezeigte Anzahl kontrollieren: Mit aktivem Filter ist dies nur die gefilterte Auswahl. „Alle“ bedeutet alle veröffentlichten Adressbucheinträge, nicht automatisch sämtliche Konten oder Eigentümer ohne hinterlegte E-Mail.
4. Unter **Neue E-Mail → Versandweg** **Über Hauskreis · kein eigenes Postfach nötig** wählen. Bei bereitem Portalversand ist dieser Weg vorbelegt. Das Verbinden eines privaten Postfachs ist nicht erforderlich.
5. Betreff, Nachricht und bei Bedarf Anhänge ergänzen.
6. **Empfänger & Anhänge prüfen** öffnen. Absender, tatsächlichen Betreff/Text, Antwortadresse, alle Empfänger und Anhänge kontrollieren.
7. Die Weitergabeberechtigung bestätigen und erst dann **Jetzt über Hauskreis senden** drücken.
8. Ergebnis abwarten. **Angenommen ist keine Zustellbestätigung.** Bei „unklar“, „teilweise“ oder einer unterbrochenen Anfrage nicht unbesehen erneut senden. Administration anhand des Auftrags und Zeitpunkts beim Mailanbieter prüfen lassen.

Keine Nachricht wird beim bloßen Öffnen des Bereichs, Auswählen der Kontakte oder Erstellen der Vorschau gesendet. Es werden keine neuen Kontakte, Eigentümerkonten, Rollen oder Stimmrechte automatisch erzeugt. Eine unvollständige Kontaktliste muss weiterhin durch die Administration geprüft gepflegt werden; keine ungeprüfte Übernahme aus privaten Quellen.

## Absender, Antwort und Kopien

- Absender ist die schon freigegebene **Portaladresse aus MAIL_FROM**, nicht die private Adresse des Eigentümers.
- Der Betreff erhält die Kennzeichnung **[Hauskreis · Eigentümernachricht]**; im Nachrichtentext steht der Name des handelnden Kontos. Die Nachricht wird ausdrücklich nicht als offizielle Mitteilung der Verwaltung ausgegeben.
- Als Antwortadresse wird serverseitig die aktuelle eigene Anmelde-E-Mail eingesetzt. Damit werden diese Adresse und der Name den ausgewählten Empfängern bekanntgegeben. Vor dem Versand zeigt die Vorschau dies an. Eine beliebig eingegebene Absender-/Antwortadresse wird nicht übernommen.
- Bei persönlich geprüftem Zugang ohne E-Mail bleibt die persönliche Antwortadresse leer; Antworten gehen an die Portaladresse. Ob diese tatsächlich Antworten empfangen kann, muss der Betreiber prüfen. Ein reiner No-Reply-Absender ist dafür ungeeignet.
- Alle ausgewählten Kontakte stehen im verdeckten Verteiler (BCC). Im sichtbaren An-Feld steht nur die Portaladresse, nicht ein anderer Empfänger.
- **Die Portaladresse erhält pro Versandgruppe eine Kopie der Nachricht einschließlich Anhängen.** Das muss im betrieblichen Datenschutz- und Postfachkonzept berücksichtigt werden. Portalversand ist keine private Direktkommunikation ohne Betreiberbeteiligung.
- Es werden höchstens 49 ausgewählte Kontakte je Gruppe übergeben; bei mehr Kontakten erfolgt eine Aufteilung. Die Portaladresse kann daher bei großen Nachrichten mehrere Kopien erhalten. Doppelte Adressen in der Auswahl werden zusammengefasst.
- Bei Fehlern in einer Gruppe werden keine weiteren Gruppen versucht und keine Gruppen automatisch wiederholt. Schon angenommene Gruppen bleiben angenommen. Die Statuszahlen unterscheiden angenommene, abgelehnte und unklare/nicht mehr versuchte Empfänger. Eine genaue spätere Auswahl nur fehlender Empfänger setzt eine Prüfung beim Anbieter voraus.

## Anhänge, Speicher und Grenzen

Bis zu 100 Kontakte, 10 Anhänge und zusammen 2.500.000 Byte je Auftrag. PDF, PNG, JPG/JPEG, TXT, DOCX und XLSX mit den bestehenden Typ-/Signaturprüfungen. Das ist kein Virenscanner. Anhänge werden durch E-Mail-Versand nicht als gemeinsame Dokumente veröffentlicht.

Vorschauen sind kontogebunden, 30 Minuten gültig und auf dem Server verschlüsselt. Nach abgeschlossenem Versuch werden Nachricht und Anhänge aus der Vorschau entfernt. Bei unterbrochenen Prozessen verbleibt der Auftrag in Bearbeitung/unklar und wird **nicht automatisch erneut versendet**; abgelaufene Vorschauinhalte werden beim nächsten Mailbox-Aufruf entfernt. Ohne spätere Aufrufe ist eine betriebliche regelmäßige Bereinigung erforderlich. Schlüssel-/Serverzugriff ist keine Ende-zu-Ende-Verschlüsselung.

Die zusätzliche Zählertabelle speichert Konto, zufällige Auftragskennung, Zeitpunkt, Empfängeranzahl, Status und Annahmezahlen – keine Betreff-, Nachrichtentexte, Anhänge oder Empfängerlisten. Die Zähler werden bei folgenden Mailbox-Aufrufen nach 30 Tagen entfernt; eigene Statushistorie und allgemeines Aktionsprotokoll bleiben nach dem betrieblichen Fristenkonzept gesondert bestehen. Kopien bei Absender, Anbieter, Empfänger und Backups werden nicht zurückgerufen.

## Schutz vor Fehlversand und Missbrauch

- Nur authentifizierte, aktuell freigeschaltete Eigentümer/Administration; kein öffentlicher Mailverteiler.
- Nur veröffentlichte, nicht entfernten Parteien zugeordnete bzw. bewusst gepflegte Kontakte. Keine beliebigen frei eingegebenen Zieladressen.
- CSRF-Schutz und ausdrückliche Bestätigung, serverseitige Prüfung der Empfänger und Konfiguration unmittelbar vor Übergabe.
- Bereits verarbeitete Auftragskennung wird nicht erneut versendet. Wiederholte Klicks erzeugen keinen erneuten Anbieterauftrag derselben Vorschau. Ein komplett neu erstellter Auftrag ist dagegen ein neuer Versand: bei unklarem Status nicht neu anlegen.
- Pro Konto maximal 5 Aufträge/Stunde und 20/24 Stunden. Gemeinsam maximal 30 Aufträge/Stunde, 100/24 Stunden und 3000 ausgewählte Empfänger/24 Stunden. Die Limits gelten auch für Admins, sind keine Tarifzusage und kein garantierter Kostenrahmen. Anbietergrenzen können deutlich niedriger sein. Portal-Kopien und weitere Sicherheitsmails verbrauchen zusätzlich Anbieterbudget.
- Limits werden vor der Übergabe in einer Datenbanktransaktion reserviert; unklare/abgelehnte Versuche zählen mit. Keine automatischen Neuversuche, keine freien SMTP-Hosts, keine Weiterleitung von Anbieterzugängen an beliebige URLs.

## Installation ohne Terminal

1. Vorher regulär die produktive Datenbank und Uploads sichern.
2. Wenn **Admin-Abstimmungen-Version admin-poll-delete-1** bereits vollständig installiert ist: **Hauskreis-Portalmail-Kleinupdate.zip** entpacken. Enthaltene Dateien im bestehenden Repository-Hauptordner zusammenführen, gleichnamige Programmdateien ersetzen. Unterordner einschließlich `.github` zusammenführen. Nicht die ZIP selbst hochladen und nichts vorher löschen.
3. Bei älterem/unklarem Stand **Hauskreis-Portalmail-Teil-1.zip**, **Teil-2.zip** und **Teil-3.zip** dieser Veröffentlichung verwenden; jeder Teil enthält weniger als 100 Dateien. Alternativ Gesamt.zip. Paketvarianten nicht mischen. Die vollständigen Teile enthalten alle bisherigen Korrekturen; kein eigenständiges Premium-Redesign.
4. Commit und Push des vollständigen Updates abschließen. Deployment des neuesten Commits abwarten, nicht nur das alte Image neu starten. Das Dockerfile übernimmt den neuen Mailadapter; eine neue Datenbanktabelle wird additiv beim Start ergänzt.
5. Abmelden, neu laden und als Eigentümer erneut anmelden. **E-Mail & Adressbuch** prüfen. Zuerst eine bewusst gewählte, eigene erreichbare Testadresse aus dem geprüften Adressbuch verwenden, erst nach bestätigtem Funktionstest an alle senden.

**Behalten:** bestehende Datenbank, Konten, Freigaben, Dateien, Stimmen, Infobeiträge, Railway-Volume, DATA_DIR, SECRET_KEY, Resend-/SMTP-/Anbieter-Konfiguration und übrige produktive Einstellungen. Kein neues Setup und keine neue Registrierung. Bestehende private OAuth-Verbindungen bleiben erhalten.

## Nur falls oben nicht „Bereit“ steht

Die bestehende Mailkonfiguration prüfen, keine Schlüssel im Chat teilen oder ins Repository schreiben.

**Vorhandenes Resend:** MAIL_PROVIDER=resend, gültige bisherige RESEND_API_KEY, freigegebene reine E-Mail-Adresse in MAIL_FROM und MAIL_SEND_ENABLED=1. Die Absenderdomain muss beim Anbieter verifiziert sein; ein Testkonto kann Empfänger einschränken. Die Bereitschaftsanzeige kann nicht prüfen, ob Domainprüfung, Guthaben oder Anbieterfreigaben tatsächlich abgeschlossen sind.

**Vorhandenes SMTP:** MAIL_PROVIDER=smtp, SMTP_HOST, SMTP_SEND_ENABLED=1, MAIL_FROM sowie erforderliche SMTP_USER/SMTP_PASSWORD; nur Port 465 mit SMTP_SECURITY=ssl oder Port 587 mit SMTP_SECURITY=starttls. Portfreigaben des Hosters bleiben notwendig.

Wenn Sicherheitscodes bereits über einen vollständig eingerichteten Dienst gesendet werden, sind normalerweise keine neuen Zugangsdaten nötig. Die Nachrichtensendung kann dennoch an Domain-, Empfänger-, Budget- oder Versandrichtlinien des Anbieters scheitern. Eine funktionsfähige Sicherheitsmail ist keine Garantie für Sammelversand an beliebige Empfänger.

**Separater Not-Aus:** PORTAL_MAIL_ENABLED=0 in den bestehenden Hostingvariablen schaltet nur diesen neuen Portalversand aus. Sicherheitsmails und private Postfachverbindungen bleiben erhalten. Ohne gesetzte Variable ist Portalversand nach diesem ausdrücklich gewünschten Update für freigeschaltete Eigentümer verfügbar, sofern der bestehende Maildienst bereit erscheint. Das bedeutet nicht, dass eine Nachricht automatisch gesendet wird.

## Prüfung und Status

347 Backendtests in 25 Suiten und alle 19 Chromium-Browserabläufe bestanden. Neue Prüfungen umfassen Eigentümerversand ohne privates Postfach, geschützte veröffentlichte Empfänger, Konfigurationswechsel, Widerruf, CSRF/Bestätigung, verschlüsselte Anhänge, idempotente Wiederholung, Zeit-/Empfängerlimits, Teilannahme/Timeout, Antwortadresse einschließlich Offline-Zugang, Resend-BCC-Gruppen, SMTP-TLS und Vorschausperre. Browserprüfung mit 320/390/768/1440 Pixeln, Empfängerauswahl, Anhang, Vorschau und ausdrücklichem Portalversand ohne erfasste JavaScript-/CSP-Fehler. Bisherige private Postfachwege weiter regressionsgeprüft.

Alle Anbieteraufrufe wurden simuliert. Keine echten E-Mails, keine produktiven Zugangsdaten, kein Produktivdatenzugriff und kein Deployment. Kein Docker-Neubau oder Test auf physischen Handys. Rechtliche Grundlagen, Datenschutzinformation, Betreiberpostfach, Anbieterbedingungen und reale Zustellbarkeit müssen vor Nutzung geprüft werden. Die Chat-Gmail-Verbindung wird nicht für den Portalversand verwendet.
