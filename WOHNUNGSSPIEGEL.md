# Der Wohnungsspiegel
## Eine nachvollziehbare Akte pro Wohnung

**Stand: 01.12.2026.** Erweiterung der funktionsfähigen Hauskreis-Vorschau. Noch keine für echte personenbezogene Daten freigegebene Produktivinstallation. Keine vollständige Buchhaltung, keine automatische Prüfung einer Jahresabrechnung.

## Was du in der Vorschau findest

Links **Wohnungsspiegel** auswählen. Die Beispiele `DEMO-001` bis `DEMO-008` und `DEMO-012` sind frei erfunden. Eine Eigentümerpartei hat zwei Wohnungsakten. Keine Daten aus der hochgeladenen Eigentümer-Versandliste wurden übernommen.

### 1. Wohnungsakte wählen

Die Verwaltung sieht alle angelegten Wohnungsakten. Ein freigegebenes Eigentümerkonto sieht nur die Akten, die seiner Eigentümerpartei ausdrücklich zugeordnet sind. Die Zuordnung entsteht nicht automatisch durch gleiche Namen oder Adressen. Gemeinschaftseigentum wird separat angezeigt.

Eine Wohnungsakte enthält:
- eindeutige Einheitsnummer,
- Haus-/Eingangsbezeichnung,
- Etage und Lage,
- optional Wohnfläche,
- zugeordnete Eigentümerpartei und interne Hinweise.

Wohnungen und Stimmrechtseinheiten sind getrennt: Eine neu angelegte Wohnung erzeugt keine zusätzliche Stimme. Die im bestehenden Stimmrechtsverzeichnis gespeicherte Freitextliste von Wohnungsnummern wird durch diese Erweiterung nicht automatisch mit der neuen Wohnungsaktentabelle abgeglichen; vor Produktivnutzung beide Verzeichnisse kontrolliert konsolidieren.

### 2. Übersicht und Chronik

Die Übersicht zeigt direkt zugeordnete Rechnungsbeträge und ausdrücklich hinterlegte Gemeinschaftsanteile. Eine Chronik zeigt Maßnahmen, zugeordnete Gemeinschaftsanteile und hochgeladene Dokumente in zeitlicher Folge. Die Daten werden aus den in der App erfassten Einträgen erzeugt, nicht aus Kontoauszügen oder einem automatischen PDF-Import.

Der Jahresfilter bezieht sich bei Maßnahmen auf das gespeicherte Maßnahmen-/Belegdatum, bei Abrechnungen auf das Abrechnungsjahr und bei Dokumenten auf das zugeordnete Dokumentjahr. Die Dokumentchronik zeigt den tatsächlichen Uploadzeitpunkt. Es gibt keinen getrennten Zahlungszeitpunkt und damit keine zahlungsstrombezogene Jahresauswertung.

### 3. Maßnahmen & Kosten

Die Administration kann Reparaturen, Investitionen, Wartungen und sonstige Maßnahmen anlegen und bearbeiten. Erfasst werden Datum, Beschreibung, Auftragnehmer, Rechnungsnummer, Bearbeitungsstatus und getrennte Beträge:

| Stufe | Bedeutung |
|---|---|
| Geplant | Noch keine tatsächlichen Kosten |
| Beauftragt | Hinterlegter Auftragsbetrag |
| Rechnung | Dokumentierter Rechnungsbetrag |
| Bezahlt | Dokumentierter Zahlungsbetrag zu dieser Rechnung |

**Diese Stufen dürfen nicht addiert werden.** Im Wohnungsspiegel werden sie getrennt angezeigt. Es werden keine Buchungssätze, Steuerwerte, Kontobewegungen oder Rücklagenentwicklungen geführt.

Geldbeträge werden serverseitig in ganzen Cent gespeichert. Negative Beträge, mehr als zwei Nachkommastellen und Zahlungen oberhalb des hinterlegten Rechnungsbetrags werden abgewiesen. Separate Gutschriften, Stornorechnungen, Teilrechnungsfolgen und negative Korrekturbuchungen sind noch nicht implementiert.

Bei gleicher Auftragnehmerbezeichnung und gleicher Rechnungsnummer blockiert die App eine weitere Erfassung (ohne Berücksichtigung der Groß-/Kleinschreibung). Das ist nur eine einfache Doppelungskontrolle: abweichende Schreibweisen oder fehlende Rechnungsnummern können weiterhin Doppelungen ermöglichen. Quellen und Zuordnung müssen geprüft werden.

Der Bereich eines bestehenden Vorgangs (Wohnung oder Gemeinschaft) lässt sich beim Bearbeiten nicht ändern. Bei Fehlzuordnung ist ein geregelter administrativer Korrekturprozess erforderlich; keine Änderungen direkt in der Produktivdatenbank ohne nachvollziehbare Sicherung und Prüfung.

### 4. Gemeinschaftskosten richtig behandeln

Dach, gemeinsame Heizung oder Außenanlagen werden einmal im Bereich **Gemeinschaftseigentum** erfasst. Die Gemeinschaftsrechnung wird nicht als volle Rechnung in jede Wohnungsakte kopiert.

Für einen Anteil:
1. Betroffene Wohnung auswählen.
2. **Maßnahmen & Kosten → Kostenanteil zuordnen** öffnen.
3. Gemeinschaftsvorgang mit hinterlegtem Rechnungsbetrag auswählen.
4. Den außerhalb der App geprüften Betrag für diese Wohnung eingeben.
5. Verteilungsgrundlage dokumentieren und Prüfung bestätigen.

Es wird **kein Schlüssel aus Wohnungszahl, Eigentümerzahl oder Wohnfläche automatisch berechnet**. Eine Bestätigung durch die Administration ist keine unabhängige rechtliche Prüfung. Die Summe aller erfassten Anteile darf den Gemeinschaftsrechnungsbetrag nicht überschreiten. Eine bestehende Zuordnung derselben Wohnung und Maßnahme wird aktualisiert, nicht doppelt hinzugefügt. Die App stellt noch nicht sicher, dass sämtliche Anteile vollständig verteilt sind.

### 5. Jahresabrechnungen

Unter **Jahresabrechnungen → Jahreswerte erfassen** werden pro Wohnung und Jahr zwei ausdrücklich vergleichbare Ausgangsbeträge aus der persönlichen Einzelabrechnung manuell hinterlegt:
- Kosten-/Lastenbetrag,
- dazugehörige Vorschüsse.

Die App zeigt deren rechnerische Differenz als Nachzahlung, Guthaben oder ausgeglichen. **Das ist keine allgemeingültige Berechnung eines beschlossenen oder fälligen Abrechnungssaldos.** Besonderheiten wie Rücklagen, Abgrenzungen, Beschlüsse oder weitere Abrechnungsbestandteile sind gesondert zu prüfen. Ein Prüfstatus dokumentiert nur die Markierung durch die Administration.

Eine zweite Speicherung für dieselbe Wohnung und dasselbe Jahr aktualisiert den vorhandenen Eintrag. Jahreswerte werden nicht zu den Maßnahmenkosten addiert; Rechnungen können bereits Bestandteil der Jahresabrechnung sein.

### 6. Dokumentenakte

Beim Upload werden Wohnung/Bereich, Jahr, Dokumentart und optional eine zugehörige Maßnahme ausgewählt. Unterstützte Kategorien: persönliche Einzelabrechnung, Rechnung, Angebot, Vertrag, Bericht und Sonstiges.

- Persönliche Einzelabrechnungen benötigen zwingend eine Wohnung und ein Jahr.
- Für eine Gesamtabrechnung den Bereich Gemeinschaft und die Kategorie Bericht wählen.
- Ein zugeordnetes Dokument und sein verknüpfter Vorgang müssen zum selben Wohnungs-/Gemeinschaftsbereich gehören.
- Wohnungsdokumente können nicht durch Auswahl „alle“ öffentlich für die ganze WEG gemacht werden. Der Server erzwingt den Wohnungszugriff.
- Beim Upload wird die Empfängerliste aus den aktuell freigegebenen, zugeordneten Konten festgehalten. Die Administration behält Zugriff.
- Für jeden späteren Download sind sowohl aktuelle Wohnungszuordnung als auch Aufnahme in diese Empfängerliste erforderlich.
- Neue Eigentümer oder später neu angelegte Konten erhalten alte persönliche Dokumente nicht automatisch. Eine neue Freigabe muss nach Berechtigungsprüfung ausdrücklich erfolgen; eine nachträgliche Freigabeoberfläche für bestehende Wohnungsdokumente ist noch nicht implementiert. In dieser Version ist ein kontrollierter erneuter Upload möglich.

Das Zugriffskonzept regelt nur die technische Berechtigung. Gesetzliche Einsichtsrechte, Datenschutz, Aufbewahrung und konkrete Ansprüche sind außerhalb der App zu prüfen. Aktuell zugeordnete Konten sehen die bisherige Maßnahmenhistorie ihrer Wohnung; Beschreibungen sollten deshalb keine unnötigen personenbezogenen Informationen früherer Eigentümer enthalten.

**Es gibt noch kein OCR und keine automatische Analyse oder Buchung von PDF-Inhalten.** Eine PDF hochzuladen allein erzeugt keine Kostenpositionen und keine Jahreswerte. Die Zuordnung und Erfassung erfolgt manuell durch die Administration. Eigentümerkonten sind im Wohnungsspiegel zunächst lesend; eigene Schadensmeldungen und eigene Uploads sind hier noch nicht implementiert.

### 7. A4-PDF pro Wohnung

Im Kopf der Wohnungsakte **Wohnungsspiegel als A4-PDF** wählen. Der Bericht beachtet den Jahresfilter und die Zugriffsrechte. Er enthält:
- Wohnungsstammdaten,
- direkt dokumentierte Maßnahmen und Kostenstufen,
- ausdrücklich zugeordnete Gemeinschaftsanteile und Grundlage,
- hinterlegte Jahreswerte mit rechnerischer Differenz,
- Liste der für das exportierende Konto sichtbaren Wohnungsdokumente.

Dokumentinhalte werden nicht als PDF-Anhang zusammengeführt. Der Bericht ist eine Informationsübersicht, kein beglaubigter Beleg, keine vollständige Buchhaltung und keine Rechtswirksamkeitsbestätigung.

## Betrieb und Migration

`property_module.py` wird von `app.py` geladen. Es legt eigene Tabellen an und ergänzt die vorhandene Dokumenttabelle um nullable Wohnungs-, Vorgangs- und Jahresverweise sowie eine Kategorie. Bestehende allgemeine Dokumente bleiben erhalten und zunächst ohne Wohnungszuordnung. Vor jedem Einsatz auf einer vorhandenen Datenbank: Sicherung erstellen und Migration zuerst mit einer Kopie prüfen. Das Eigentümerverzeichnis wird nicht automatisch importiert.

Für bestehende echte Daten ist eine geprüfte Zuordnung beziehungsweise ein kontrollierter Import gesondert erforderlich. Neue Wohnungsakten können manuell durch die Administration angelegt werden. Eine Oberfläche für Eigentümerwechsel an bestehenden Wohnungsakten und historische Eigentumszeiträume ist noch nicht enthalten.

Die ursprünglichen Produktivbetriebs-Vorbehalte gelten unverändert: getrenntes Hosting, HTTPS, SMTP, Datenschutz, Backups, Sicherheitsprüfung und fachliche Prüfung von Stimmrechten und Verfahren. Die öffentliche Vorschau darf keine echten Eigentümerdaten oder Abrechnungen erhalten.

## Prüfungen

```bash
python test_app.py
python test_property.py
```

Insgesamt 21 Integrationstests. Zusätzlich wurden die Anlage und Bearbeitung von Maßnahmen, Jahreswerten und Gemeinschaftsanteilen sowie Dokumentupload, Eigentümeransicht und PDF-Download im Browser geprüft. Desktop und Mobilansicht wurden geprüft. Kein externer E-Mail-Dienst oder Produktivserver wurde eingerichtet.
