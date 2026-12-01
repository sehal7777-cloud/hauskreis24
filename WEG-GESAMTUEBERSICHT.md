# Allgemeiner WEG-Finanzspiegel

## Freigabe und Abgrenzung

Der Nutzer hat ausdrücklich die Anzeige echter bereinigter WEG-Gesamtzahlen in der öffentlichen Testvorschau gewählt. Persönliche Abrechnungswerte und Plananteile werden nicht veröffentlicht. Ebenso entfernt sind Eigentümernamen, Privatadressen, Wohnungs-/Hausnummern, Auftragnehmer, Rechnungs-/Originalbelegnummern, Bankdaten und Original-PDFs. Die Aussage bezieht sich auf die echten Daten; die übrigen App-Bereiche enthalten weiterhin deutlich gekennzeichnete fiktive Personen und Wohnungsakten.

**Keine garantierte rechtliche Anonymität:** Wer den Zusammenhang kennt, kann die Gemeinschaft möglicherweise anhand der Kombination von Beträgen und Vorgängen wiedererkennen. Die aktuelle Freigabe ist keine allgemeine Erlaubnis für weitere personenbezogene Veröffentlichungen.

## Angezeigt

- **Überblick:** echte allgemeine Zahlen mit Kosten-/Rücklagenabgrenzung.
- **Kosten 2025:** 28 Kostenpositionen, Gesamtspalten und Rücklagenentwicklung.
- **Reparaturen 2025:** 48 verallgemeinerte Kontobuchungen mit Kategorie, Suchfunktion, Kategorieauswahl und Detaildialog.
- **Gesamtplan 2027:** 18 Kostenpositionen und geplante Rücklagenzuführung, ohne persönliche Vorschüsse.
- Gesamtbericht als PDF und bereinigter Reparatur-CSV-Export.

## Verifizierte Rechenbeziehungen

- Kostenblöcke 2025: **363.837,24 EUR** = **85.374,73 EUR** + **278.462,51 EUR**.
- Rücklagenbewegung der Abrechnung: **50.000,16 EUR** − **42.106,14 EUR** = **7.894,02 EUR**.
- Abrechnungssumme: **363.837,24 EUR** + **7.894,02 EUR** = **371.731,26 EUR**.
- Reparaturkonto: **48** Buchungen = **14.133,66 EUR**, bereits in den Kosten enthalten.
- Heiz-/Wasserkosten **181.443,11 EUR** sind ebenfalls bereits enthalten.
- Gesamtplan 2027: **346.293,20 EUR** geplante Ausgaben + **50.000,00 EUR** geplante Rücklagen = **396.293,20 EUR**.
- Buchmäßige Rücklagenentwicklung, Spalte „Bezahlt“: Endstand **26.140,90 EUR**; kein Nachweis eines tatsächlich verfügbaren separaten Bankguthabens.

Es findet keine Addition von enthaltenen Unterpositionen zum Gesamtbetrag statt. Umlagefähigkeit wird nur entsprechend der Vorlage bezeichnet und nicht rechtlich bestätigt. Es gibt hier keine Daten für 2026. Der Plan 2027 wird nicht als Ist-Kosten oder wirksam beschlossener Zahlungsanspruch ausgegeben.

## Quellen

Verwendet wurden nur die WEG-Gesamtspalten der Jahresabrechnung 2025, die verallgemeinerten Buchungen des Reparaturkontos 47500 und die WEG-Gesamtspalten des Wirtschaftsplans 2027. Die persönliche Energie-Unterabrechnung wurde nicht veröffentlicht. Die Herkunft ist in der App mit neutralen Dokumentbezeichnungen und Seitenbereichen gekennzeichnet, ohne personenbezogene Dateinamen.

Kein unabhängiger Beleg-, Leistungs-, Zahlungs- oder Rechtsnachweis. Die tatsächliche Zweckmäßigkeit, Ausführung und Beschlussfassung der Maßnahmen wurde nicht geprüft. Die Einteilung der Reparaturen in Themenkategorien ist eine redaktionelle Übersicht; Regiekosten sind nicht automatisch die Kosten der betreuten Handwerkerleistung.

## Installation / Datenübernahme

Der Server liest ausschließlich `DATA_DIR/weg_general.json`. Die mitgelieferte Datei `freigegebene_daten/weg_gesamt.json` wird **nicht automatisch** in eine neue Produktionsinstallation übernommen. Das verhindert eine unbeabsichtigte Veröffentlichung in anderen Installationen.

Für eine bewusst eingerichtete lokale Vorschau:

```bash
mkdir -p data
cp freigegebene_daten/weg_gesamt.json data/weg_general.json
APP_PREVIEW=1 python app.py
```

Für den echten Betrieb bedarf es weiterhin einer getrennten geschützten Umgebung und entsprechender Berechtigungen. Die grundsätzlichen Produktivbetriebsgrenzen aus der README gelten unverändert. Eigenständige Uploads beliebiger Dokumente werden nicht automatisch in diesen Gesamtdatensatz überführt.

`general_module.py` liefert den freigegebenen Datensatz im angemeldeten App-Zustand aus. PDF und CSV benötigen ebenfalls ein freigegebenes Konto. In der öffentlichen Demo kann jedoch jede Person die fiktive Administration wählen; die Zahlen sind daher wie ausdrücklich vereinbart als öffentlich zugänglich zu betrachten.

## Tests

```bash
python test_app.py
python test_property.py
python test_general.py
```

25 Integrationstests insgesamt. Die Gesamtansicht, Tabellenanzahlen, Reparatursuche, Detaildialog, CSV-/PDF-Downloads sowie Mobilansicht wurden im Browser geprüft. Die eingebettete Vorschau und der CSV-Download wurden zusätzlich in einem opaken iframe ohne Cookies getestet.

## Neuordnung der Hausakten

Auf ausdrücklichen Wunsch wurden die bisherigen neun fiktiven Wohnungsakten samt Beispielmaßnahmen, Einzelabrechnungen, Kostenanteilen und zwei zugeordneten Beispieldateien zurückgesetzt. Stattdessen bestehen neun leere **Hausakten**, nicht neun Wohnungen: Dresdner Straße 2, 4, 6, 8, 10, 12 und Friedrichstraße 20, 22, 24. Geradzahlige Hausnummernbereiche wurden zugrunde gelegt. Keine echten Eigentümer wurden zugeordnet. Die freigegebenen WEG-Gesamtzahlen bleiben unverändert. Persönliche Jahresabrechnungen dürfen Hausakten nicht zugeordnet werden. Die übrigen Portalbereiche (etwa Abstimmungen und Mitgliedskonten) bleiben fiktive Beispiele.


## Ergänzung 2024

2024 ist jetzt als geprüftes Abrechnungsjahr verfügbar: 26 Kostenpositionen, 46 bereinigte Reparaturen und 13 Buchungen des Kontos „Reparaturen aus Rücklage“. Die WEG-Gesamtübersicht bietet eine Jahresauswahl und jahresbezogene Exporte. Im X-/Y-Kostenvergleich sind 2024 und 2025 als belegte Jahreswerte mit Linie sichtbar. Wichtig: Kostenblöcke und Abrechnungssumme einschließlich Netto-Rücklage getrennt vergleichen. Einzelwerte und Originale ausschließlich privat. Details: `2024-IMPORT-UND-VERGLEICH.md`.
