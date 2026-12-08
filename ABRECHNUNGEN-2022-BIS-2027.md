# Ergänzung: Jahresübersicht 2022 bis 2027

Programmstand `archive-2022-2027-1`. Enthält die Lade-/Uploadkorrektur und die zentrale Admin-Anbieter-Einrichtung aus den vorigen Lieferungen. Noch kein Live-Deployment durch diese Lieferung.

## Gewünschter Stand

Die zusätzlich bereitgestellten Abrechnungen **2022 und 2023** sind als getrennte Jahre ergänzt. Keine Addition zu den Kosten eines anderen Jahres, keine Vermischung von Planung und Abrechnung.

| Jahr | Datenart | WEG-Gesamtbetrag |
|---|---|---:|
| 2022 | Abrechnungssumme einschließlich Netto-Rücklagenbewegung | 284.970,92 € |
| 2023 | Abrechnungssumme einschließlich Netto-Rücklagenbewegung | 281.607,11 € |
| 2024 | Abrechnungssumme einschließlich Netto-Rücklagenbewegung | 340.834,20 € |
| 2025 | Abrechnungssumme einschließlich Netto-Rücklagenbewegung | 371.731,26 € |
| 2026 | Wirtschaftsplan einschließlich geplanter Rücklagenzuführung | 357.063,84 € |
| 2027 | Wirtschaftsplan einschließlich geplanter Rücklagenzuführung | 396.293,20 € |

2026 und 2027 sind **Planwerte**, keine tatsächlich abgerechneten Ausgaben. Im Abrechnungsvergleich sind diese Jahre deshalb nicht als echte Ist-Abrechnung ausgefüllt. Im Planvergleich stehen sie separat zur Verfügung.

## Inhalt der Ergänzung

- Freigegebene Gesamtspalten der Kostenpositionen, ausgewiesene Kostenblöcke, Rücklagenzuführung und -entnahmen, Abrechnungssumme sowie buchmäßige Rücklagenentwicklung aus 2022 und 2023.
- Neue belegte Positionen wie Glasfaseranschluss, Mietverwaltung, Auslagen Bewohner, „Haushaltsnahe“ laut Vorlage und Erlöse Zigarettenautomat sind einzeln auswählbar. Keine bloß ähnlich klingenden Kostenarten automatisch zusammengeführt.
- **2023: 54,45 € Erträge** stehen als **−54,45 €** kostenmindernd in der Rechnung. Sie werden nicht als zusätzliche Kosten addiert. Einnahmen, Kosten und Rücklagen sind getrennt nachvollziehbar.
- **2022: −4.589,51 € Rechts-/Beratungskosten** werden mit dem ausgewiesenen Minuszeichen übernommen, nicht stillschweigend positiv gemacht.
- Die Gesamtabrechnungen weisen für Reparaturen 2022 **6.742,61 €**, 2023 **10.276,87 €** aus. Es liegen dazu keine Reparatur-Einzelbuchungslisten vor. Die App zeigt ausdrücklich „Einzelbuchungen nicht vorgelegt“, statt fremde Maßnahmenlisten eines anderen Jahres zu verwenden oder fehlende Listen als null Maßnahmen auszugeben. Kein leerer scheinbar vollständiger Buchungsexport.
- Finanzübersicht, Jahresvergleich, einzelne Kostenarten und Gesamtbericht-Export unterstützen beide neuen Jahre.
- Der bestehende PDF-Import unterstützt die in diesen Vorlagen vorhandenen zusätzlichen Positionen und den Ertragsblock. Ertragszwischensumme und Gesamtabrechnung müssen einschließlich beider Spalten centgenau aufgehen. Unbekannte oder widersprüchliche Zeilen bleiben gesperrt.

**Nicht enthalten:** Original-PDFs, Eigentümernamen, persönliche Abrechnungs-/Zahlungsanteile, Bankdaten oder eine automatische Zuordnung der persönlichen Angaben zu einer Wohnung. Die öffentlichen Programmdateien enthalten ausschließlich die freigegebenen WEG-Gesamtwerte. Die PDFs müssen für diese Jahresergänzung nicht erneut ins Portal hochgeladen werden.

## Rechnerischer Abgleich

| Bestandteil | 2022 | 2023 |
|---|---:|---:|
| Nicht zur Bewohnerumlage bestimmte Kosten laut Vorlage | 60.556,93 € | 162.146,57 € |
| Zur Bewohnerumlage bestimmte Kosten laut Vorlage | 212.969,72 € | 181.562,74 € |
| Erträge, kostenmindernd | 0,00 € | −54,45 € |
| Kostenblöcke nach Erträgen | 273.526,65 € | 343.654,86 € |
| Rücklagenzuführung laut Abrechnungsbrücke | 50.000,16 € | 50.000,16 € |
| Rücklagenentnahmen | −38.555,89 € | −112.047,91 € |
| **Abrechnungssumme** | **284.970,92 €** | **281.607,11 €** |

Alle Positionen wurden gegen die Gesamtspalten der gelieferten PDFs geprüft; die Kostenblock-, Ertrags-, Rücklagen- und Abrechnungssummen gehen centgenau auf. Auch die buchmäßigen Rücklagen-Endstände der Spalte „Bezahlt“ sind getrennt abgeglichen. Das ist keine unabhängige Bank-, Leistungs- oder rechtliche Prüfung.

## Einbau ohne Terminal

1. Bestehende Datenbank und Uploads regulär sichern.
2. **Hauskreis-Jahre-2022-2027-Korrektur.zip** entpacken. Die enthaltenen Dateien im Hauptordner des bestehenden Repositorys ersetzen/ergänzen, Unterordner zusammenführen. Nichts vorher löschen. Nicht die ZIP selbst oder einen zusätzlichen umschließenden Ordner hochladen.
3. Alle Änderungen zusammen committen/pushen und das vorhandene Deployment abwarten.
4. Abmelden, Seite vollständig neu laden, erneut anmelden. Falls nötig am Computer Strg+Umschalt+R. Browserdateien tragen nun `archive-2022-2027-1`.
5. **Übersicht → Abrechnung / Ist → Jahr**: 2022, 2023, 2024 und 2025 stehen bereit. **Wirtschaftsplan**: 2026 und 2027. **Alle Jahre vergleichen** für die getrennte Jahresdarstellung öffnen.

Keine neue Registrierung oder Verwaltungseinrichtung. Datenbank, Uploads, Konten, Rechte, Rechnungen, eigene Zahlen, Pläne, Nachrichten, Abstimmungen, Postfachverbindungen, Railway-Volume, DATA_DIR, SECRET_KEY und übrige produktive Konfiguration unverändert behalten. Das Paket enthält keine produktive Datenbank und keine privaten Originaldateien.

Die Korrektur ist kumulativ seit der vollständigen Portalmail-Fassung `owner-portal-mail-1`, einschließlich der späteren Mail-Einrichtung und Upload-/Ladeverbesserung. Ältere/unklare Ausgangsstände bitte mit **Hauskreis-Jahre-2022-2027-Gesamt.zip** oder allen drei vollständigen Teilen derselben Veröffentlichung aktualisieren, nicht verschiedene Veröffentlichungen mischen.

## Vorhandene Werte haben Vorrang

Die Zusatzdatei `freigegebene_daten/abrechnungen_2022_2023.json` ergänzt im genehmigten 72-Einheiten-WEG-Datensatz nur **fehlende** Abrechnungsjahre. Bereits vorhandene Jahresdatensätze in der lokalen `weg_general.json` werden weder ersetzt noch auf die Festplatte zurückgeschrieben. Eigene bestätigte Vergleichswerte in der Datenbank behalten wie bisher Vorrang. Nicht zu diesem freigegebenen Datensatz gehörende lokale Finanzdaten werden nicht automatisch mit den WEG-Jahren vermischt.

Wenn 2022 oder 2023 nach dem Einbau fehlen oder andere Werte zeigen: zuerst Deployment und Browserstand prüfen. Vorhandene lokale Jahressätze/eigene bestätigte Bereichswerte können bewusst Vorrang haben. Nicht Datenbank oder lokale Zahlen löschen, um die Anzeige zu erzwingen.

## Prüfung und Grenzen

376 Backendtests in 26 Suiten bestanden. Alle 19 Chromium-Browserabläufe bestanden; die von der letzten Datensatz-Abgrenzung betroffenen Finanz-/Vergleichsabläufe wurden nochmals ausgeführt. Der Finanzbrowser prüft die realen freigegebenen Jahressummen, den kostenmindernden Ertrag, fehlende Reparatur-Einzelbuchungen, Jahresvergleich und mobile Breiten. Bestehende Upload-/Ladezeit-, Mailrechte-, Planprivatsphäre-, Konto- und Inhaltsregressionen bleiben geprüft.

Beide gelieferten PDFs wurden lokal mit dem erweiterten Parser ausgewertet und jede freigegebene Kostenposition gegen die Zusatzdatei verglichen. Keine Originale oder persönlichen Angaben in den Release-ZIPs. Kein Produktivdatenzugriff, keine neue Anbieterregistrierung, kein E-Mail-Versand und kein Live-Deployment. Kein Docker-Neubau oder physisches Handy getestet.
