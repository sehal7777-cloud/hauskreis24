> **Premium-Feinschliff:** Sammelfreigabe ausschließlich bestehender geprüfter Eigentümerkonten sowie Bearbeiten/Entfernen von Eigentümerstammdaten: `PREMIUM-FEINSCHLIFF-UPDATE.md`. Historische Referenzen bleiben geschützt; keine Kontoanlage aus Kontakt-E-Mails.

> **Ohne Terminal:** Hausverwaltung jetzt direkt unter **Zugangsschutz → Hausverwaltung hinzufügen** freigeben. Die Verwaltung setzt ihr Passwort selbst mit E-Mail-Code. Siehe `EINFACH-ERSETZEN-VERWALTUNGSZUGANG.md`. Bestehende Konten werden nicht ersetzt.

> **Aktuelle Ergänzung:** `PREMIUM-PORTALE-UND-RECHNUNGEN.md`. Hausverwaltung jetzt nur PDF-Rechnungseingang, keine Löschung eigener Dateien und kein Zugang zu anderen Bereichen.

# Dein Adminzugang und die Dateirechte

**Stand: 01.12.2026 · umgesetzt und lokal geprüft, noch nicht im Internet bereitgestellt.**

## 1. Was du als Admin kannst

Unter **Zugangsschutz** findest du alle 67 Eigentümerparteien. Du kannst geprüfte Zugänge zulassen, sperren, erneut freigeben und entfernen. Du kennst nicht die Passwörter der Eigentümer; jede Person setzt ihr eigenes Passwort.

Unter **Dokumente** darfst du auch fremde Uploads löschen oder deren **Dateinamen und Dokumentjahr** korrigieren. Der Originalinhalt eines PDFs wird nicht verändert. Ist der Inhalt falsch, lösche die Datei und lade die richtige Fassung hoch. Eine Datei hochzuladen oder zu löschen ändert die fachlich importierten Vergleichswerte nicht automatisch; diese sind separat zu prüfen und nur administrativ zu korrigieren.

Nur die Administration ändert zentrale Finanz-/Planwerte, Wohnungszuordnungen und gemeinsame Prüfvermerke. Die Hausverwaltung darf keine Rechnungen mehr einer Buchung zuordnen oder den gemeinsamen Prüfstatus ändern.

## 2. Dein erster echter Adminzugang

Es gibt **kein vorgegebenes gemeinsames Adminpasswort und keinen hier erzeugten Zugangscode**. Das private Ausgangspaket enthält weiterhin keine echten Benutzerkonten. Der Knopf „Testvorschau als Admin öffnen“ ist nur eine Design-Testansicht und kein produktiver Zugang.

Vor dem ersten echten Zugang müssen Hosting, HTTPS-Domain und Sicherheits-E-Mail-Versand eingerichtet sein. Anschließend legt der technische Betreiber dein erstes Admin-Konto **einmalig auf dem Server** über `manage.py create-admin` mit deiner tatsächlichen E-Mail-Adresse an. Das eigene Passwort wird verdeckt eingegeben, nicht in Befehlszeilen, Chatnachrichten oder öffentliche Dateien geschrieben. Die genaue Einrichtung steht in `DEPLOYMENT-START.md`.

Danach meldest du dich im Portal so an:

1. Eingang **Administration** wählen, deine geprüfte Admin-E-Mail und dein Passwort eingeben.
2. Den **neuen achtstelligen E-Mail-Code** eingeben, der an deine Adresse gesendet wurde.
3. **Zugangsschutz** öffnen und die Eigentümerzugänge verwalten.

Der E-Mail-Code gilt **10 Minuten**, maximal **5 Versuche** und nur einmal im anfordernden Browser. **Bei jeder neuen Anmeldung** ist ein neuer Code erforderlich. Die einmalige Einrichtung ist keine dauerhafte Umgehung der Anmeldung. Ohne funktionierenden Mailversand bleibt der Adminzugang gesperrt, statt auf einen unsicheren Ersatz zurückzufallen.

## 3. Eigentümer mit E-Mail freigeben

1. Identität und Eigentümerberechtigung persönlich oder über einen bereits bekannten Kontaktweg prüfen. Namen/Anschrift allein genügen nicht.
2. **Zugangsschutz → E-Mail prüfen / zulassen** wählen.
3. Tatsächliche geprüfte E-Mail eintragen und Identitätsprüfung bestätigen.
4. Die Person öffnet auf der Anmeldeseite **Eigentümerzugang aktivieren**, setzt ihr eigenes Passwort mit mindestens 14 Zeichen und bestätigt die Nutzungsbedingungen.
5. Sie bestätigt den Aktivierungscode aus ihrer E-Mail.

Spätere Anmeldungen erfolgen mit Passwort und neuem E-Mail-Code. Eine bloße E-Mail im Kontaktverzeichnis ist noch keine Freigabe.

## 4. Eigentümer ohne E-Mail: deine einmalige persönliche Freigabe

1. Die Eigentümerperson und ihre Berechtigung prüfen.
2. **Zugangsschutz → Einmalcode ohne E-Mail** bei der richtigen Partei wählen.
3. Persönliche Prüfung und sichere Übergabe bestätigen.
4. Das Portal zeigt **Zugangskennung, Einladungsnummer und Einmalcode genau bei der Ausgabe**. Diese drei Angaben der geprüften Person persönlich oder per Brief geben. **Nicht als Gemeinschaftsdatei hochladen und nicht in Gruppenchats teilen.**
5. Die Person öffnet **Einmalcode ohne E-Mail einlösen**, trägt alle drei Angaben ein und setzt selbst ihr Passwort.
6. Danach meldet sie sich mit ihrer **HK-Zugangskennung und ihrem eigenen Passwort** an.

Der Aktivierungscode ist **72 Stunden gültig**, nach erfolgreichem Einlösen sofort ungültig und nach **5 Fehlversuchen** gesperrt. Bei Neuausgabe wird der alte Code ungültig. Der Klartextcode wird nicht gespeichert oder protokolliert und kann nicht erneut angezeigt werden.

**Wichtiger Unterschied:** Ohne E-Mail gibt es bei späteren Anmeldungen **keinen E-Mail-Zweitfaktor**. Dies ist ein bewusst freigegebener, weniger stark abgesicherter Passwort-Sonderzugang mit Missbrauchsbegrenzung, nicht dieselbe Absicherung wie dein Adminzugang. Für Administration und Hausverwaltung gibt es diesen Sonderweg nicht. Bei vorhandener E-Mail bzw. einem bestehenden anderen Konto darf der Offline-Weg nicht zur Umgehung verwendet werden.

Bei vergessenem Passwort: Die Person wendet sich an dich. Nach erneuter Identitätsprüfung wählst du **Neuer Einmalcode / Passwort-Reset**. Das beendet den alten Zugang sofort bis zur neuen Passwortfestlegung; bestehende Sitzungen werden widerrufen. Das alte Passwort musst und kannst du nicht auslesen.

## 5. Rechte an Dateien

| Aktion | Du als Admin | Eigentümer | Hausverwaltung |
|---|:---:|:---:|:---:|
| Freigegebene Gemeinschaftsdateien ansehen/herunterladen | Ja | Ja | Ja |
| Gemeinsam freigegebene Zahlen vergleichen | Ja | Ja | Ja |
| Gemeinschaftsbelege hochladen | Ja | Ja | Nur lesbare PDF-Rechnungen |
| Eigene Uploads löschen | Ja | Ja | Nein |
| Fremde Uploads löschen | Ja | Nein | Nein |
| Dateiname/Jahr korrigieren | Ja | Nein | Nein |
| Gemeinsame Zuordnungen, Vergleichsdaten, Prüfstände ändern | Ja | Nein | Nein |
| Eigentümerzugänge verwalten | Ja | Nein | Nein |
| Persönliche Unterlagen anderer Parteien ansehen | Administrativ, zweckgebunden | Nein | Nein |

Gemeinschaftsdateien werden nach Bestätigung der Berechtigung/Schwärzungen für berechtigte Eigentümer sichtbar. Die Hausverwaltung sieht ausschließlich eigene eingereichte PDF-Rechnungen. Es gibt keine zusätzliche allgemeine Admin-Prüfschleife. Vorher unnötige personenbezogene Angaben schwärzen. **Keine automatische Schwärzung, kein integrierter Virenscanner.** Dateitypprüfung ist kein Schadsoftware-Nachweis.

Persönliche Abrechnungen und Wirtschaftspläne müssen beim Upload der eigenen Wohnung und dem Jahr zugeordnet werden und bleiben auf den berechtigten Personenkreis beschränkt. Altunterlagen werden neuen Konten nicht pauschal freigegeben; dafür bleibt die gesonderte Admin-Freigabe notwendig.

Dateien können unter **Dokumente** hochgeladen und verwaltet werden. Hochladen ist noch kein automatischer PDF-Datenimport. Gleicher Dateiinhalt wird **per SHA-256** auch bei anderem Dateinamen oder anderem Konto als Dublette abgewiesen; es wird keine zweite Kopie gespeichert und keine neue Freigabe erzeugt. Auch gleichzeitige doppelte Uploads sind geprüft. Inhaltlich neu gespeicherte/gescannte PDFs können andere Bytes haben und erfordern weiterhin eine fachliche Prüfung.

## 6. Löschen und Sperren

- **Konto sperren:** Unterbindet den Zugang und beendet laufende Sitzungen. Die Eigentümerzuordnung und Dokumente bleiben bestehen.
- **Zugang sperren:** Entzieht zusätzlich die Zulassung der Eigentümerpartei und macht offene Codes ungültig.
- **Konto erneut freigeben:** Bei E-Mail-Konten nach erneuter Prüfung. Ohne E-Mail einen neuen persönlichen Einmalcode ausgeben.
- **Zugang entfernen:** Entfernt das Konto aus der aktiven Kontenliste, widerruft Sitzungen/Codes und entzieht die Anmeldemöglichkeit. Technische Referenzen in Dokumenten, Verfahren und Prüfprotokollen bleiben erhalten. Das ist keine pauschale Löschung aller gesetzlich aufzubewahrenden Daten.
- **Datei löschen:** Entfernt die Datei aus der App und dem aktiven Uploadspeicher. Eine verknüpfte Rechnungsprüfung wird auf „Rechnung fehlt“ zurückgesetzt. Private Originale erscheinen nicht beim nächsten Aufruf wieder automatisch. Falls die physische Dateientfernung wegen eines Serverfehlers misslingt, wird dies ausdrücklich gemeldet.
- Bereits heruntergeladene Kopien und vorhandene Sicherungen werden durch eine Portal-Löschung **nicht** entfernt. Aufbewahrungs- und Löschfristen sind gesondert festzulegen.

Dein eigenes Admin-Konto lässt sich über diese Oberfläche weder sperren noch entfernen. Eigentümerfreigaben erzeugen kein automatisches Stimmrecht und keine zusätzlichen Stimmen durch mehrere Wohnungen. Bestehende gesonderte Abstimmungs-/Diskussionsfunktionen werden durch diese Dateirechte nicht rechtlich erweitert.

## 7. Grenzen und Stand

Sitzungen enden nach höchstens 8 Stunden bzw. 30 Minuten ohne authentifizierte Aktivität. Zugänge werden serverseitig geprüft; versteckte Knöpfe allein sind nicht der Schutz.

Die Änderungen wurden mit synthetischen Konten und simuliertem Mailtransport getestet. **Keine echten Eigentümerkonten, Einladungscodes oder E-Mails erzeugt/verschickt. Kein Hostingstart im Internet.** Vor Echtbetrieb sind weiterhin TLS/SMTP, Backups und Wiederherstellung, Malware-Prüfung, Rechtsgrundlagen und ein unabhängiger Sicherheitscheck erforderlich. Das private ZIP enthält vertrauliche Originale und ist **unverschlüsselt**.


## Persönliche Postfächer und gemeinsames Adressbuch

Neue Funktion getrennt vom bestehenden Portal-/Resend-Versand. Siehe [STARTLOGO-UND-EIGENES-POSTFACH.md](STARTLOGO-UND-EIGENES-POSTFACH.md): geprüfte gemeinsame Sichtbarkeit, private OAuth-/App-Passwort-Verbindungen, explizite Empfänger-/Anhangsprüfung, Grenzen und Anbieterregistrierung. Keine neuen Konten oder Zugangsänderungen beim Import. Hausverwaltung erhält keinen Zugang. Original-PDF und private Import-CSV gehören nicht ins Repository. `SECRET_KEY` für verschlüsselte Postfachdaten erhalten; Trennen löscht lokale Verbindung, Anbieterfreigaben separat widerrufen. Kein Live-Anbietertest.


## CSV-Sammelfreigabe ohne einzelne Adresseingabe

Neues Uploadfeld direkt unter Zugangsschutz: CSV auswählen, automatische Zuordnung prüfen und alle passenden vorhandenen Eigentümer gemeinsam zulassen. Passende bestehende Konten aktivieren; keine Kontoanlage, keine Passwort-/Stimmrechtsänderung, kein Mailversand. Unklare Fälle separat. Siehe [CSV-SAMMELFREIGABE.md](CSV-SAMMELFREIGABE.md).
