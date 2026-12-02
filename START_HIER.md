> **Neuestes Update:** Für die drei Anmeldeeingänge, den Themenchat und die jetzt strengere Hausverwaltungsrolle gilt zuerst `PREMIUM-PORTALE-UND-RECHNUNGEN.md`. Ältere Demo-Beschreibungen unten sind historische Hinweise.

> **Aktueller Produktivstand:** `DEPLOYMENT-START.md` ist für die neue geschützte Installation maßgeblich. Login zuerst, geprüfte E-Mail + OTP, eingeschränkte Verwaltungsrolle und Belegprüfung. Die weiter unten beschriebene öffentliche Demo ist strikt vom echten Datenbestand getrennt.

# Willkommen bei Hauskreis

Eine gemeinsame Web-App für eure WEG – jetzt mit eigenem Wohnungsspiegel pro Einheit.

## Neu: Eigentümer und E-Mail

Unter **Eigentümer** findest du jetzt das Eigentümerverzeichnis, E-Mail-Kontakte, Listenimport und **E-Mail an alle** mit Vorschau und Bestätigung. In der öffentlichen Vorschau bleiben Kontakte fiktiv und Live-Import/Versand gesperrt. Die echten 67 Parteien wurden separat privat vorbereitet. Siehe `EIGENTUEMER-UND-MAIL.md`.

## Neu: Die WEG-Gesamtübersicht

Die aktuelle Live-Vorschau startet direkt mit den ausdrücklich freigegebenen allgemeinen Gesamtzahlen. Unter **WEG-Gesamtübersicht** findest du Überblick, Kosten 2025, 48 bereinigte Reparaturbuchungen und den Gesamtplan 2027. Persönliche Beträge, Originaldateien und Identifikatoren werden nicht veröffentlicht. Andere Bereiche bleiben fiktive Beispiele.

## Neu: Der Wohnungsspiegel

Öffne links **Wohnungsspiegel** und wähle eine fiktive Beispielwohnung. Dort findest du:
- **Übersicht:** dokumentierte Kosten und eine zeitliche Chronik.
- **Maßnahmen & Kosten:** Reparaturen, Wartungen und Investitionen; Planung, Auftrag, Rechnung und Zahlung getrennt.
- **Jahresabrechnungen:** manuell hinterlegte Jahreswerte und rechnerische Differenz.
- **Dokumentenakte:** Unterlagen mit Wohnungs-, Jahres- und Kategoriezuordnung.
- **A4-PDF:** den Wohnungsspiegel für ein Jahr oder alle erfassten Jahre herunterladen.

Gemeinschaftsmaßnahmen liegen separat. Ein Kostenanteil wird nur nach ausdrücklicher Zuordnung angezeigt. Kein automatisches Auslesen hochgeladener PDFs und keine vollständige Buchhaltung. Details: `WOHNUNGSSPIEGEL.md`.

## Jetzt in der Vorschau testen

1. Öffne die Live-Vorschau **Hauskreis · Eigentümerportal**.
2. Du bist zunächst als fiktive Administratorin **Anna Weber** angemeldet.
3. Unter **Abstimmungen** kannst du ein unverbindliches Meinungsbild erstellen, abstimmen und einen A4-Bericht herunterladen.
4. Unter **Austausch** kannst du ein Thema eröffnen und antworten.
5. Unter **Dokumente → Datei teilen** kannst du eine unkritische Testdatei mit allen oder nur ausgewählten Konten teilen.
6. Unter **Eigentümer** kannst du Konten prüfen und Stimmrechtseinheiten zuordnen.
7. Über das Kontomenü unten links wechselst du zur **Eigentümeransicht**, um die eingeschränkten Rechte zu testen.
8. Zum Testen der Registrierung: im Kontomenü abmelden und **Konto erstellen** wählen.

**Bitte nur erfundene Daten verwenden. Jede Person mit Vorschauzugriff kann die Test-Administration öffnen.**

## Was diese erste Version noch nicht leistet

- Noch kein eingerichtetes, dauerhaftes Produktivhosting und keine eigene Domain.
- Noch kein angeschlossener E-Mail-Dienst. Passwort-Reset ist programmiert, versendet ohne SMTP-Konfiguration aber keine E-Mail.
- Noch keine rechtlich geprüften Eigentümer, Stimmrechte oder Vollmachten.
- Noch keine fertige Datenschutzerklärung oder Freigabe für echte Beschlussverfahren.
- Keine Mehrkandidatenwahl, geheime Wahl, virtuelle Eigentümerversammlung oder automatische rechtliche Verkündung.

Der A4-Bericht ist eine **Ergebnisdokumentation**, keine Garantie eines rechtswirksamen Beschlusses.

## Für euren echten Start brauchen wir

- Den Namen und die vollständige Anschrift der WEG und beider Häuser.
- Das geprüfte Eigentümerverzeichnis: genaue Personen-/Eigentümerkonstellationen statt bloßer Anzahl an Wohnungen.
- Die geltende Stimmordnung aus Teilungserklärung/Gemeinschaftsordnung und Prüfung des beabsichtigten Verfahrens.
- Ein geeignetes Hosting, eine Domain, einen E-Mail-Dienst und eine zuständige Administration.
- Einrichtung und Prüfung von Datenschutz, Datensicherung und Zugriffsschutz.

## Für die technische Einrichtung

Im Paket findest du den vollständigen Quellcode, `README.md` mit Einrichtungsanleitung, Docker-Grundlagen und automatisierte Tests. Die Vorschau-Datenbank und Zugangsschlüssel werden absichtlich nicht mitgeliefert. Eine neue lokale Vorschau legt ihre fiktiven Daten selbst an.

## Haus → Wohnung → Kosten

Der Wohnungsspiegel ist jetzt hierarchisch angeordnet: neun Häuser, darunter jeweils acht Wohnungen. Anklicken öffnet Einzelkosten und Kontowerte; fehlende Werte sind „Nicht erfasst“. Echte Eigentümer-/Einzelwerte bleiben im privaten Paket. Siehe `HAUS-UND-WOHNUNGSSTRUKTUR.md`.

## Klare Auswahl & geprüfte Nummern

Gebäude-Dropdown → darunter nur dessen Wohnungen → rechts die gewählte Wohnung. Die ursprünglichen Nummern 1–72 ersetzen die lokale Zählung. Schrift schwarz; Dateien per integriertem PDF-/Textbetrachter öffnen. Siehe `ZUORDNUNG-GEPRUEFT.md`.

## Jahresarchiv und Kostenvergleich

Der Wohnungsspiegel beginnt jetzt mit **Jahr → Gebäude → Wohnung**. Über **Jahr ergänzen** können alte und künftige Jahre vorbereitet werden. Die eigene Seite **Kostenvergleich** zeigt Diagramme und Tabellen nach Jahren, Gebäuden oder Wohnungen, mit getrennten Ist-/Planwerten und sichtbarer Datenabdeckung. Details: `KOSTENVERGLEICH-UND-JAHRESARCHIV.md`.

### Echte X-/Y-Diagramme

Der Kostenvergleich enthält nun eine beschriftete X-/Y-Achse mit Euro-Skala: Jahreswerte als Punkte und Linien, Gebäude/Wohnungen als senkrechte Säulen. Fehlende Werte bleiben Lücken. Punkt-/Säulenauswahl zeigt Quellen, SVG-Export ist möglich.


## Ergänzung 2024

2024 ist jetzt als geprüftes Abrechnungsjahr verfügbar: 26 Kostenpositionen, 46 bereinigte Reparaturen und 13 Buchungen des Kontos „Reparaturen aus Rücklage“. Die WEG-Gesamtübersicht bietet eine Jahresauswahl und jahresbezogene Exporte. Im X-/Y-Kostenvergleich sind 2024 und 2025 als belegte Jahreswerte mit Linie sichtbar. Wichtig: Kostenblöcke und Abrechnungssumme einschließlich Netto-Rücklage getrennt vergleichen. Einzelwerte und Originale ausschließlich privat. Details: `2024-IMPORT-UND-VERGLEICH.md`.


## Alle Kostenarten im Vergleich

Neu: 37 Ist- und 34 Plan-Kennzahlen, gegliederte Kostenarten-Auswahl mit Suche und Schnellwahltasten. Alle vorhandenen Abrechnungs-/Planpositionen sind einzeln vergleichbar; Bezeichnungen werden quellentreu zugeordnet. Fehlende Positionen bleiben fehlend. Einzelwerte nur soweit dokumentiert und für das Konto freigegeben. Details: `ALLE-KOSTENARTEN.md`.


## Ergänzung: Wirtschaftsplan 2026 und Vergleich mit 2027

Der geprüfte Wirtschaftsplan 2026 ist nun zusätzlich verfügbar. Jahresauswahl für Pläne in der WEG-Gesamtübersicht, eigenständiger Plan-PDF-Export und Plan-Vergleichslinie 2026/2027. Die erneut bereitgestellte Datei 2027 ist byteidentisch und wird nicht doppelt erfasst. Details: `WIRTSCHAFTSPLAENE-2026-2027.md`.


## Adminrechte, eigene Uploads und persönliche Einmalfreigabe

Aktueller Stand: Eigentümer dürfen Gemeinschaftsdateien und eigene Unterlagen nach ihren Rechten hochladen und eigene Uploads löschen. Die Hausverwaltung hat ausschließlich den PDF-Rechnungseingang mit eigenem Status; keine Löschung und keine anderen Bereiche. Siehe `PREMIUM-PORTALE-UND-RECHNUNGEN.md`. Nur der Admin darf fremde Uploads löschen, Namen/Jahr korrigieren und gemeinsame Prüfstände/Zuordnungen ändern. Identische Dateien werden per Inhaltsprüfsumme abgewiesen. Geprüfte Eigentümer ohne E-Mail erhalten einen persönlich übergebenen Einmal-Aktivierungscode; Admin bleibt Passwort + E-Mail-OTP. Anleitung und Sicherheitsgrenzen: `ADMIN-ZUGANG-UND-DATEIRECHTE.md`.
