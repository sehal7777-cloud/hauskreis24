# Einfache Abstimmungen für alle freigeschalteten Eigentümer

Stand 01.12.2026 · Cacheversion `owner-polls-1`.

## So geht es jetzt

Unter **Abstimmungen → Abstimmung erstellen** können Administration und alle freigeschalteten Eigentümerkonten ein neues unverbindliches Meinungsbild starten:

1. **Deine Frage** eingeben.
2. **Beschreibung** bei Bedarf ergänzen – freiwillig.
3. **Abstimmen bis** wählen; 14 Tage sind vorbelegt.
4. **Abstimmung starten** drücken.

Kein Verfahren-Auswahlfeld, kein formeller Prüfvermerk und keine Meldung über „0 geprüfte Stimmrechtseinheiten“ in dieser einfachen Erstellmaske. Der Startknopf befindet sich in einer festen Fußzeile außerhalb des scrollenden Inhalts und bleibt auf kleinen Bildschirmen sichtbar. Die Datumsdarstellung folgt dem Browser/Gerät; intern wird UTC gespeichert.

Antworten: **Ja, Nein oder Enthaltung**. Vor dem Speichern bestätigt die Person ihre unverbindliche Antwort. Antworten sind namentlich gespeichert, nicht geheim und in dieser Version nachträglich nicht änderbar. Fragen und Teilnehmerkreis werden beim Start festgehalten.

## Wer darf erstellen und antworten?

Alle freigeschalteten Eigentümerkonten dürfen erstellen. Bei **neu gestarteten einfachen Meinungsbildern** dürfen die beim Start freigeschalteten Eigentümerparteien mit mindestens einem aktiven berechtigten Konto antworten, auch ohne formelle Stimmrechtsfreigabe. Es zählt höchstens **eine Antwort je Eigentümerpartei**, nicht je Konto oder Wohnung. Mehrere Konten derselben Partei erzeugen keine zusätzlichen Antworten.

Die Eigentümerpartei muss am Konto hinterlegt sein. Die App erfindet diese Zuordnung nicht aus Namen oder E-Mail-Adressen. Freigaben nur in einer Kontaktliste oder E-Mail-Zulassungen ohne aktiviertes Konto machen noch keine aktive Teilnehmerpartei. Ohne eine einzige aktive zugeordnete Partei erscheint eine gezielte Fehlermeldung. Spätere Freigaben erweitern den beim Start festgehaltenen Teilnehmerkreis nicht rückwirkend; dazu ein neues Meinungsbild starten. Gesperrte Konten können auch nach einem Start nicht weiter abstimmen.

Ersteller dürfen ihr eigenes **neues einfaches Meinungsbild** beenden; nicht das einer anderen Person. Die Administration behält ihre Abschlussrechte. Namentliche Gesamtergebnisberichte bleiben der Administration vorbehalten; Eigentümer sehen aggregierte Ergebnisse und ihre eigene gespeicherte Antwort. Kein automatischer E-Mail-Versand durch Erstellen oder Abstimmen.

## Unverbindlich bleibt unverbindlich

Ein Meinungsbild ist **kein rechtsverbindlicher WEG-Beschluss**. Die Funktion setzt keine Eigentümerprüfung, Vollmacht oder formelle Rechtsprüfung außer Kraft und vergibt keine formellen Stimmrechte.

Formelle Verfahren bleiben der Administration vorbehalten und sind über **„Formelles Verfahren vorbereiten · nur Administration“** getrennt erreichbar. Die bestehenden Verzeichnis-/Stimmkontenprüfungen bleiben wirksam. Auch die bisher fehlerhaft aufgebaute Verfahrensauswahl wurde korrigiert.

**Bereits vorhandene Abstimmungen werden nicht umgestellt.** Ihre Fragen, Antworten, Teilnehmerkreise und bisherigen Stimmrechtsregeln bleiben erhalten. Beim Start wird lediglich eine neue Datenbankspalte mit dem bisherigen Modus als Standard ergänzt; die Datenbank wird nicht ersetzt. Nur neu gestartete einfache Meinungsbilder verwenden die ausdrücklich bestätigte neue Teilnahmeregel.

## Installation ohne Terminal

- `Hauskreis-Einfache-Abstimmungen-Korrektur.zip` entpacken.
- Dateien und Ordner im Hauptverzeichnis des bestehenden Programm-Repositories zusammenführen und gleichnamige Programmdateien ersetzen; `.github` übernehmen. Nicht die ZIP-Datei selbst hochladen.
- Deployment abwarten, Seite neu laden und erneut anmelden. Bei alter Darstellung Browsercache der Seite leeren.
- Im Eigentümereingang **Abstimmungen → Abstimmung erstellen** prüfen.

Das Änderungsarchiv ist kumulativ ab dem vollständigen Stand „Startlogo & Postfach“. Es enthält auch alle zuletzt gelieferten Korrekturen: Gebäude-/Wohnungsübersicht für Eigentümer, angeheftete einzeilige Kopfzeile, persönliche Wirtschaftspläne und CSV-Sammelfreigabe.

Bei älterem/unklarem Ausgangsstand beide vollständigen Teile `Hauskreis-Einfache-Abstimmungen-Teil-1.zip` und `Teil-2.zip` dieser Veröffentlichung verwenden. Jeder Teil enthält weniger als 100 Dateien. Das Gesamtarchiv ist die Alternative zu beiden Teilen.

**Vorher sichern. Bestehende Datenbank, Stimmen, Konten, Uploads, Railway-Volume und produktive Einstellungen behalten.** `DATA_DIR`, `SECRET_KEY`, `PUBLIC_URL`, Betreiberangaben, Mail-/OAuth-Einstellungen nicht verändern. Keine neue Einrichtung oder erneute Kontofreigabe nötig.

## Prüfungen und Grenzen

- **300 synthetische Backendtests in 23 Suiten bestanden**, darunter 13 neue Tests für Eigentümererstellung, Antworten ohne formelle Stimmrechte, eine Antwort je Partei, alte Abstimmungsregeln, eingefrorenen Teilnehmerkreis, Sperrung, Gast-/Hausverwaltungsrechte, fremde Abschlussversuche, PDFs und CSRF.
- **17 Chromium-Browserprüfungen bestanden.** Neuer Browserlauf mit echtem Eigentümer-Passwort-/OTP-Ablauf bei simuliertem E-Mail-Transport: einfache Erstellung, freiwillige Beschreibung, zwei Parteien antworten, eigener Abschluss und getrennte Adminmaske.
- 320/390/768/1440 px: kein Seitenüberlauf, Startknopf im sichtbaren Bereich und nicht unter dem Formular verdeckt. Mobile Darstellung nach abschließender Fußzeilenkorrektur erneut geprüft und Screenshot kontrolliert.
- Python-/JavaScript-Syntax, Repository-/Paketinhalt, Archivintegrität und Ausschluss privater Importadressen geprüft.

Keine echten Konten oder E-Mail-Provider für Tests verwendet. Keine Produktivdatenänderung, kein GitHub-Upload, kein Deployment und kein Versand durch diese Lieferung. Keine physischen Mobilgeräte oder Docker-Neubauten getestet. Bildschirmtastatur-/Gerätebesonderheiten können abweichen. Rechtsgrundlagen, Informationspflichten und Aufbewahrungsfristen bleiben vom Betreiber festzulegen.
