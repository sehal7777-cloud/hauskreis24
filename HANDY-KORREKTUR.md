# Handy-Korrektur für die bestehende Hauskreis-App

## Behobene Darstellungsfehler

- Exporttasten „Diagramm als SVG“ und „Tabelle als CSV“ stehen auf kleinen Bildschirmen untereinander und überschreiten nicht mehr die Kartenbreite.
- Diagramme werden auf Handybreite neu aufgebaut, statt die große Desktop-Grafik samt Schrift stark zu verkleinern. Achsen und Datenpunkte beginnen oben im Grafikfeld; der große obere Leerraum entfällt.
- Zoomtasten, Zurücksetzen, Höhenregler und Standardgröße bleiben innerhalb des Bildschirms.
- Zusammenfassungskarten und Filter haben begrenzte Mindestbreiten und umbrechende Beschriftungen.
- Bei Änderung der Bildschirmbreite/Orientierung werden die Achsen neu gezeichnet. Reine Höhenänderungen durch die mobile Browserleiste setzen den Zoom nicht zurück. Ein bereits geöffnetes Menü bleibt beim Neuzeichnen geöffnet.
- Fehlende Daten werden weiterhin als fehlend angezeigt, nicht als Null oder erfundener Betrag.

**Noch nicht von uns live installiert.** Das kleine Paket setzt die bereits sichtbare neue Oberfläche voraus. Es ändert ausschließlich die Darstellung, keine Finanzdaten, Eigentümer, Zugänge oder E-Mail-Einstellungen.

## Vier Dateien ersetzen

`Hauskreis-Handy-Korrektur.zip` herunterladen und entpacken. Nicht das ZIP selbst auf GitHub hochladen.

### 1. Drei Dateien in `static`

Im bestehenden GitHub-Repository den Ordner **static** öffnen. Dort **Add file → Upload files** und diese drei Dateien aus dem entpackten Ordner `static` auswählen:

- `xy_chart.js`
- `ui_refinement.css`
- `ui_refinement.js`

Mit **Commit changes** speichern und gleichnamige Dateien ersetzen.

### 2. Eine Datei in `templates`

Im bestehenden GitHub-Repository den Ordner **templates** öffnen. Dort mit **Add file → Upload files** die entpackte `templates/index.html` ersetzen und committen.

**Nicht ins Hauptverzeichnis hochladen.** Die vier Dateien müssen ihre bestehenden Ordnerpfade behalten.

### 3. Build und Handy prüfen

Warten, bis Railway den letzten Commit mit allen vier Dateien erfolgreich gebaut und deployt hat. Danach den Website-Tab auf dem Handy neu laden; falls die alte Darstellung bleibt, den Tab schließen und die Website erneut öffnen. Es müssen keine Konten oder App-Daten gelöscht werden.

Keine Railway-Variable ändern, kein neues Volume anlegen, nichts unter `/data` löschen. Ein Datenbankimport ist für diese Korrektur nicht erforderlich.

## Zum Hinweis „Noch nicht vergleichbar“

Auf dem eingesendeten Screenshot ist **2025** ausgewählt. Eine Jahresentwicklung benötigt mindestens zwei bestätigte Jahreswerte derselben Kennzahl und desselben Bereichs. Für den Jahresvergleich **Alle Jahre** auswählen und prüfen, ob beide Abrechnungen bestätigt übernommen wurden. Plan und Abrechnung bleiben getrennt. Ein einzelner gewählter Jahreswert oder fehlende Daten werden durch diese Layoutkorrektur nicht zu einer Mehrjahresentwicklung.

## Lokale Prüfung

Mobile Vergleichsseite frisch bei 320, 360, 375, 390, 430 und 600 Pixel Bildschirmbreite geladen: Exporttasten, Diagramm und Steuerung liegen innerhalb des Viewports. Normale SVG-Schriftgröße statt Desktop-Verkleinerung, kompakte Darstellung, fehlende Werte, Zoom und vergrößerte Tastenbeschriftung geprüft. Bestehende Oberflächen-, PDF-, Kontaktimport- und Zugangs-/Upload-Browserchecks ebenfalls bestanden.

Die Tests verwenden ausschließlich synthetische lokale Daten und Chromium-Touchemulation. Kein physisches iPhone und kein echter Safari-Browser wurden hier geprüft. Nach dem Deploy auf dem eigenen Handy kontrollieren. Es wurden weder echte E-Mails versendet noch Änderungen an der Live-Datenbank vorgenommen.
