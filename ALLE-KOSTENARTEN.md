# Alle vorhandenen Kostenpositionen vergleichen

## Bedienung

**Kostenvergleich → Abrechnung / Ist oder Planung → Kostenart suchen / Kostenart auswählen**.

Das Menü enthält aktuell **37 Ist-Kennzahlen** und **34 Plan-Kennzahlen**. Darunter alle 28 unterschiedlichen Kostenarten aus den vorhandenen Abrechnungen sowie Dachrinnenreinigung aus dem Plan 2026, die entsprechenden Planoptionen sowie Gesamtsummen, Kostenblöcke und dokumentierte Rücklagenwerte. Nicht jede Kostenart kommt in jedem Jahr oder in jedem Plan vor: Fehlende Quellpositionen bleiben fehlend, nicht null Euro.

Die Auswahl ist gruppiert:

- **Bewirtschaftung:** Hausmeister/Gartenpflege, Hausreinigung, Glasreinigung, Dachrinnenreinigung, Winterdienst, Heiz-/Wasserkosten, Niederschlagswasser, Beleuchtung/Allgemeinstrom, Müllgebühr Hausmeistertonne.
- **Versicherungen und Abgaben:** Gebäude-, Haftpflicht- und Geräteversicherung, Deichgebühr.
- **Reparaturen und Investitionen:** Reparaturkonto 47500, Haustüren, Reparaturen aus Rücklage/Konto 30104, SAT-Anlage, Fenster-/Wohnungstürtausch, Selbstbeteiligungen.
- **Verwaltung und Gebühren:** Verwaltervergütung, Rechts-/Beratungskosten, Versorger-Mahngebühren/Inkasso, Geldverkehr, Rauchwarnmeldermiete, Rücklastschriften, Nichtteilnahme Lastschrift, Eigentümer-Mahngebühren als Gesamtsumme, Auslagen, Lohnkostenausweis.
- **Summen und Rücklagen:** vorhandene Kosten-/Abrechnungssummen, reguläres Hausgeld laut Konto (wo belegt), umlagefähige/nicht umlagefähige Blöcke entsprechend der Vorlagenbezeichnung, Rücklagenzuführung, gesamte Rücklagenentnahmen und Endstand der Spalte „Bezahlt“; Plan-Gesamtbeträge und geplante Blöcke separat.

Die Schnellwahltasten öffnen häufige Kostenarten. Beim Wechsel zwischen Ist und Plan bleibt eine einzelne Kostenart nach Möglichkeit ausgewählt. Diagramm, Veränderungskennzahl, Datentabelle, CSV und SVG beziehen sich auf dieselbe Auswahl.

## Beispiel: Hausmeister / Gartenpflege – WEG-Gesamtspalte

| Quelle | Betrag |
|---|---:|
| Abrechnung 2024 | 26.970,64 € |
| Abrechnung 2025 | 51.910,57 € |
| Wirtschaftsplan 2026 | 30.000,00 € |
| Wirtschaftsplan 2027 | 52.000,00 € |

2027 ist ein Plan, keine belegte Ist-Ausgabe. Der Anstieg einer Position allein beweist keine unberechtigte Abrechnung oder ausgeführte Mehrleistung; Originalrechnungen und Leistungsumfang separat prüfen.

## Quellentreue und Datenschutz

- Alle 26 Abrechnungspositionen 2024, alle 28 Positionen 2025 und jeweils 18 Ausgabenpositionen der Pläne 2026 und 2027 werden für die WEG aus den freigegebenen Gesamtspalten bezogen.
- Unterschiedliche Bezeichnungen werden über ausdrücklich hinterlegte Zuordnungen vereinheitlicht, nicht per unscharfer Namenssuche. Beispiel: „Hausmeister-/Gartenpflege“ und „Hausmeister- und Gartenpflege“ sind dieselbe Kostenart. Versorger-Mahngebühren/Inkasso bleiben von Eigentümer-Mahngebühren getrennt.
- Neue unbekannte Positionen in einem fachlich eingepflegten Quelldatensatz bekommen eine eigene stabile Kennung und werden nicht unbemerkt einer bestehenden Kategorie zugeschlagen. Das bedeutet keine automatische Auswertung beliebiger PDF-Uploads.
- Heiz- und Wasserkosten sind in den vorhandenen Gesamtspalten zusammen ausgewiesen. Deshalb keine erfundene Aufteilung in Heizung, Warmwasser und Kaltwasser. Die Energie-Unterabrechnung umfasst teilweise einen anderen Bereich und wird nicht als WEG-weite Aufteilung verwendet.
- Winterdienst 2024 fehlt als eigene Quellposition. Deshalb kein Nullwert und keine erfundene Einsparungsrechnung.
- Persönliche Positionen sind nur im privaten Datenbestand vorhanden und folgen den bestehenden Berechtigungen. Verwaltungsrolle und fremde Eigentümerkonten erhalten keine persönlichen Vergleichswerte.
- Ein Gebäude- oder Wohnungsvergleich setzt passende dokumentierte Werte und ausreichende Abdeckung voraus. WEG-Beträge werden nicht durch neun Häuser oder 72 Wohnungen geteilt. Reparaturorte begründen keinen persönlichen Kostenanteil.
- Einzelpositionen sind in den Gesamtkosten enthalten, Rücklagenentnahmen sind Finanzierung und Rücklagenendstände keine Ausgaben. Diese Größen nicht ungeprüft addieren.

## Technik und Tests

`cost_catalog.py` enthält explizite Kostenarten und Quellenbezeichnungen. `comparison_module.py` übernimmt diese in den API-Katalog und nutzt dieselbe Zuordnung für tatsächliche und geplante Kostenpositionen. Die Oberfläche erhält den vollständigen Katalog über den zugriffsgeschützten App-Zustand.

Die Tests prüfen jede vorhandene öffentliche Position gegen ihren Quellbetrag, getrennte Gebührenarten, Plan-/Ist-Trennung, fehlende Werte, Rücklagensummen, neue Kategorien sowie die bestehenden Zugriffsrechte. Dockerfile und private Deployment-Pakete enthalten das neue Modul.


## Ergänzung: Wirtschaftsplan 2026 und Vergleich mit 2027

Der geprüfte Wirtschaftsplan 2026 ist nun zusätzlich verfügbar. Jahresauswahl für Pläne in der WEG-Gesamtübersicht, eigenständiger Plan-PDF-Export und Plan-Vergleichslinie 2026/2027. Die erneut bereitgestellte Datei 2027 ist byteidentisch und wird nicht doppelt erfasst. Details: `WIRTSCHAFTSPLAENE-2026-2027.md`.
