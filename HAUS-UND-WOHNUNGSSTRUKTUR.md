# Haus → Wohnung → Kosten und Kontowerte

## Neue Bedienung

1. **Wohnungsspiegel** öffnen.
2. Links das gewünschte Haus suchen oder auswählen.
3. Unter dem Haus erscheinen die Wohnungen. Rechts steht ausschließlich die ausgewählte Wohnung; die frühere doppelte Karten-/Baumansicht wurde entfernt.
4. Eine Wohnung anklicken: Oben erscheinen **Kosten & erfasste Zahlungen**, darunter Maßnahmen, Jahresabrechnungen und zugeordnete Dokumente.

Die Struktur umfasst neun Häuser mit je acht Wohnungen: Dresdener Straße 2, 4, 6, 8, 10, 12 und Friedrichstraße 20, 22, 24. Je Haus EG links/rechts bis 3. OG links/rechts. Die Lagen wurden aus der vorhandenen Versandliste übernommen und auf Vollständigkeit geprüft, nicht willkürlich als tatsächliche Wohnungsnummern vergeben.

## Öffentliche und private Fassung

### Öffentliche Vorschau

- 9 Hausakten, 72 untergeordnete Wohnungen.
- Ursprüngliche Wohnungsnummern **1–72** mit Haus und Lage, wie zuletzt ausdrücklich gewünscht; keine Eigentümernamen.
- Keine echten Eigentümernamen oder persönlichen Finanzwerte in den Wohnungsakten.
- Keine erfundenen Kosten und keine Verteilung der Gesamtkosten durch acht.
- Persönliche Finanzwerte können dort auch per API nicht gespeichert werden.

Andere App-Bereiche (etwa Mitglieder und Abstimmungen) enthalten weiterhin fiktive Testdaten. Der separate allgemeine WEG-Finanzspiegel enthält die ausdrücklich freigegebenen bereinigten Gesamtzahlen.

### Separates privates Paket

- Die 72 Wohnungen sind den 67 Empfängerparteien aus der Versandliste zugeordnet, weiterhin ungeprüft.
- Die Wohnungsnummern entsprechen jetzt in beiden Fassungen der Quelle. Die vollständigen Verwaltungskennungen und Eigentümerbezüge bleiben privat.
- Nur für die Wohnung mit vorhandener Einzelabrechnung wurden dokumentierte Einzelwerte 2025 übernommen. Für 71 Wohnungen fehlen Einzelabrechnungen und Zahlungsunterlagen.
- Es gibt weiterhin keine Benutzerkonten, Zugangspasswörter oder Stimmfreigaben im privaten Paket. Konto- und Eigentümerprüfung sind gesondert erforderlich.
- Der private Datensatz wurde nicht als öffentlich erreichbarer Server gestartet.

## Bedeutung der Beträge

Der neue Bereich unterscheidet ausdrücklich:

- Kosten / Lasten der Jahresabrechnung,
- reguläres Hausgeld-Soll,
- reguläres Hausgeld-Ist **laut Wohnungskonto**,
- in der Abrechnung berücksichtigte Sonderumlage (kein separater Zahlungsnachweis),
- ausgewiesenes Abrechnungsguthaben,
- gegebenenfalls ausgewiesenen, zu klärenden Rückstand,
- ausgewiesenes Guthaben nach Verrechnung,
- bereits enthaltene Heiz-/Wasser- und Reparaturkosten.

**Ist laut Abrechnungskonto ist kein unabhängiger Bankbeleg.** Es kann Zahlungen verschiedener Eigentümerzeiträume enthalten. Ein Ortsbezug einer Reparatur ist kein Nachweis persönlicher Kostentragung. Dokumentierte Unstimmigkeiten werden nicht automatisch als berechtigte Schuld übernommen.

Fehlende Werte sind `null` und werden als **Nicht erfasst** gezeigt. 0 EUR wird nur angezeigt, wenn ausdrücklich 0 erfasst wurde. Jahresabrechnung, Hausgeld, enthaltene Teilkosten und Maßnahmen werden nicht ungeprüft zusammengerechnet. Für diese Ergänzung wurde kein persönlicher Plananteil 2027 übernommen.

## Datenmodell und Rechte

- `property_units.kind`: `house` oder `unit`.
- `property_units.parent_id`: Bezug der Wohnung auf die Hausakte.
- `property_financials`: gesonderte dokumentierte Kontowerte pro Wohnung/Jahr mit Quelle und Abgrenzungshinweisen. Keine automatischen Zahlungsvorgänge.
- Administration kann alle Akten sehen. Ein freigegebenes Eigentümerkonto sieht nur die zugeordneten Wohnungen und deren übergeordnete Hausmetadaten, nicht die Einzelwerte anderer Wohnungen.
- Der Haus-Wohnungsbezug erzeugt keine Stimme und ändert keine Stimmrechte.
- Persönliche Finanzwerte sind Bestandteil des zugriffsgeschützten Wohnungs-PDFs, sofern vorhanden.

`housing_module.py` ergänzt die Hierarchie bei neun bereits neu geordneten, leeren Hausakten automatisch um die passenden Wohnungen. Vorhandene sonstige Wohnungsakten werden nicht gelöscht oder automatisch umgedeutet. Die bereinigte Struktur liegt ohne Eigentümer oder ursprüngliche Einheitenschlüssel unter `freigegebene_daten/hausstruktur.json`.

## Einzelwerte ergänzen

Nur im geschützten Echtbetrieb: Wohnung öffnen → **Kontowerte erfassen**. Jahr, belegte Werte, Quelle und Hinweise eingeben. Leere Felder bleiben unbekannt. Ein Haus ist keine Wohnung; persönliche Kontowerte lassen sich deshalb nicht an Hausakten speichern.

Das neue Kontowerte-Modul ergänzt die ältere manuelle Jahreswert-/Maßnahmenfunktion. Es ist keine vollständige Buchhaltung und kein automatisch abgestimmtes Eigentümerkonto. Eine spätere Verarbeitung weiterer Einzelabrechnungen erfordert erneute Prüfung; es wurden keine fehlenden Beträge aus den WEG-Gesamtzahlen geschätzt.

## Tests

`python test_housing.py` prüft mit fiktiven Daten Hierarchie, Rechte, Nullwerte, präzise Beträge, PDF-Ausgabe und die bereinigte Hausstruktur. Mit den bisherigen Tests insgesamt 40 Integrationstests. Die private Oberfläche wurde lokal über einen Testclient ohne öffentlich gestarteten Server geprüft.

## Korrigierte Zuordnung und klare Auswahl

Siehe `ZUORDNUNG-GEPRUEFT.md`: Friedrichstraße 22 führt Wohnung 9–16; Wohnung 16 ist 3. OG rechts. Das Gebäude wird in einem Dropdown ausgewählt; darunter stehen nur die zugehörigen acht Wohnungen. Der Bereich Dateien öffnet PDF- und Textdateien direkt in der App. PDF.js liegt lokal unter `static/vendor/pdfjs/`, ohne CDN-Zugriff.
