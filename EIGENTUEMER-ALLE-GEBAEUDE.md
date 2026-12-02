# Eigentümer sehen alle Straßen, Gebäude und Wohnungen

Stand 01.12.2026 · Programm-/Cacheversion `owner-structure-1`.

## Korrektur

Bisher wurde für Eigentümerkonten die gesamte Gebäudeauswahl nach eigener Wohnungszuordnung gefiltert. Dadurch erschien bei einem Konto ohne Zuordnung nur „Meine Wohnungsakten“ mit 0 Wohnungen. Das war eine zu enge Strukturansicht für den jetzt ausdrücklich gewünschten gemeinsamen Überblick.

Jetzt sehen alle freigeschalteten Eigentümer dieselbe Straßen-/Gebäude-/Wohnungsauswahl wie die Administration: im regulären Bestand neun Gebäude und 72 Wohnungen. Auch ohne zugeordnete eigene Wohnung lässt sich die gesamte vorhandene Struktur durchblättern. Es werden keine fremden Konten oder neuen Eigentümerzuordnungen erzeugt und keine tatsächlichen Zuordnungsfehler automatisch geraten.

### Struktur ist nicht private Akteneinsicht

Sichtbar sind Gebäudeadresse, Wohnungsnummer/-bezeichnung, Etage und Lage. Bei fremden Wohnungen erscheint ein klarer Hinweis „Gebäude- und Wohnungsübersicht“. Fremde Eigentümerzuordnungen, interne Wohnungsnotizen und Flächen werden dabei nicht ausgegeben. Persönliche Dokumente, Wirtschaftspläne, Abrechnungen, Kontowerte, Verteilungen und private Vorgänge bleiben geschützt. Nicht vorhandene Einsichtsrechte werden nicht als fehlende oder mit 0 EUR belegte Beträge dargestellt. Fremde PDF-Berichte und Plan-Uploads sind weiterhin serverseitig gesperrt, nicht nur ausgeblendet.

Bei der eigenen korrekt zugeordneten Wohnung bleiben persönliche Unterlagen und die Wirtschaftsplan-Uploadfunktion verfügbar. Fehlt eine eigene Zuordnung, muss sie getrennt geprüft werden; die gemeinsame Struktur ist trotzdem sichtbar. Die Hausverwaltung bleibt auf ihren eingeschränkten PDF-Rechnungseingang beschränkt. Gäste erhalten keinen Zugang.

## Installation ohne Terminal

1. Reguläre Sicherung des aktuellen produktiven Datenbestands erstellen.
2. `Hauskreis-Eigentuemer-Gebaeude-Korrektur.zip` herunterladen und entpacken.
3. Enthaltene Dateien und Ordner im Hauptverzeichnis des bestehenden Programm-Repositories zusammenführen und gleichnamige Programmdateien ersetzen; `.github` mit übernehmen. Nicht die ZIP-Datei selbst hochladen.
4. Deployment abwarten. Danach als Eigentümer abmelden, die Seite neu laden und neu anmelden. Bei alter Darstellung Browsercache der Seite leeren.
5. Unter Wohnungsspiegel die Gebäudeauswahl prüfen: Dresdener Straße 2, 4, 6, 8, 10, 12 sowie Friedrichstraße 20, 22, 24; im regulären Bestand je acht Wohnungen.

Das Korrekturarchiv ist kumulativ ab der vollständigen Veröffentlichung „Startlogo & Postfach“ und enthält auch CSV-Sammelfreigabe, persönliche Wirtschaftspläne und die angeheftete einzeilige Kopfzeile. Für den zuletzt gelieferten Stand ist es ebenfalls geeignet. Ist der Ausgangsstand älter oder unklar, beide vollständigen Archive `Hauskreis-Eigentuemer-Gebaeude-Teil-1.zip` und `Teil-2.zip` dieser Veröffentlichung verwenden; je weniger als 100 Dateien. `Gesamt.zip` ist die Alternative zu beiden Teilen.

**Bestehende Datenbank, Uploads, Zugangskonten, Railway-Volume und sämtliche produktiven Einstellungen behalten.** Kein neues Setup, kein Passwortreset und keine erneute E-Mail-Sammelfreigabe erforderlich. `DATA_DIR`, `SECRET_KEY`, `PUBLIC_URL`, Mail-/OAuth-Einstellungen und Betreiberangaben nicht durch Beispielwerte ersetzen. Das Update enthält keine produktiven Adressen, privaten Importlisten, Datenbanken oder Zugangsdaten.

## Prüfungen und Status

- 287 synthetische Backendtests in 22 Suiten bestanden; davon sieben neue Tests für vollständige Struktur, fehlende eigene Zuordnung, serverseitige Datentrennung, direkte Dateirechte, Verwaltung/Gäste und unveränderte Eigentümerzuordnungen.
- 16 Chromium-Browserprüfungen bestanden. Neuer Eigentümertest meldet sich mit Passwort und simuliertem E-Mail-Code an, wählt alle neun Gebäude und 72 Wohnungen aus und prüft geschützte Fremdansicht sowie weiterhin verfügbare eigene Werte/Plan-Uploads. Auch Konto ohne Wohnungszuordnung erhält vollständige Struktur.
- Ansichten mit 320, 390, 768 und 1440 px ohne Seitenüberlauf geprüft, mobiler Screenshot kontrolliert; keine erfassten JavaScript-/CSP-Fehler im neuen Browserlauf.
- Python- und JavaScript-Syntaxprüfung bestanden. Paketinhalt mit Repository abgeglichen, Archivintegrität geprüft und private Importliste ausgeschlossen.

Keine echten Konten oder E-Mail-Provider für Tests verwendet. Kein Deployment, keine Produktivdatenänderung und kein GitHub-Upload durch diese Lieferung. Keine physischen iOS-/Android-Geräte oder Docker-Neubauten getestet. Die vorliegenden produktiven Eigentümerzuordnungen können hier nicht ausgelesen werden.
