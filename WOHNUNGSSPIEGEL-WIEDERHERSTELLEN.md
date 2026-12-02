# Korrektur: fehlende Gebäude im Wohnungsspiegel

## Ursache im bisherigen Code

Die Hausakten wurden zuvor automatisch nur im Vorschaumodus erzeugt. Im Echtbetrieb wurden Wohnungen automatisch nur dann ergänzt, wenn bereits exakt die neun erwarteten Hausakten vorhanden waren. Bei einer leeren Objektstruktur konnte der Wohnungsspiegel daher leer bleiben, obwohl die Hausstrukturdatei im Paket lag.

Das ist ein bestätigter Codefehler. Wir haben keinen direkten Zugriff auf die Live-Datenbank und behaupten nicht, ihren tatsächlichen Zustand gelesen zu haben.

## Neues Verhalten

Beim Laden der App durch einen angemeldeten **Administrator** wird im Echtbetrieb geprüft:

- **Leere Objektstruktur:** Die neun belegten Häuser und 72 Wohnungen werden angelegt.
- **Eindeutig passende Teilstruktur:** Fehlende Haus-/Wohnungsakten beziehungsweise fehlende Strukturverknüpfungen werden ergänzt.
- **Unbekannte, doppelte oder widersprüchliche Akten:** Keine automatische Änderung. Der Wohnungsspiegel zeigt einen Hinweis zur Prüfung.

Die Ergänzung erfolgt innerhalb einer Datenbanktransaktion. Wiederholtes Laden erzeugt keine weiteren Akten.

### Erhalten bleiben

- Bestehende Akten-IDs und Referenzen aus Dokumenten/Finanzdaten.
- Vorhandene Eigentümerzuordnungen, Flächen, Hinweise und gepflegte Lagen.
- Alle Dateien, Finanzbeträge, Benutzerkonten und Zugangseinstellungen.

Es werden keine neuen Eigentümer, Beträge, Konten oder Zugriffsfreigaben erfunden. Eine neue Strukturwohnung ist zunächst keiner Partei zugeordnet. Die Freigabe persönlicher Unterlagen bleibt unverändert geschützt.

## Belegte Gliederung

| Gebäude | Wohnungen |
|---|---|
| Friedrichstraße 20 | 1–8 |
| Friedrichstraße 22 | 9–16 |
| Friedrichstraße 24 | 17–24 |
| Dresdener Straße 2 | 25–32 |
| Dresdener Straße 4 | 33–40 |
| Dresdener Straße 6 | 41–48 |
| Dresdener Straße 8 | 49–56 |
| Dresdener Straße 10 | 57–64 |
| Dresdener Straße 12 | 65–72 |

Wohnung 16 liegt laut vorhandener Liste in **Friedrichstraße 22, 3. Obergeschoss rechts**. Es werden keine lokalen Wohnungsnummern 1–8 mehrfach vergeben.

## Aktuellen Gesamtstand einspielen

Die neu bereitgestellten Pakete `Hauskreis-Wohnungen-Teil-1.zip` und `Hauskreis-Wohnungen-Teil-2.zip` enthalten gemeinsam den vollständigen aktuellen Stand, einschließlich Finanzstartseite, Kostenarchiven, Handy- und E-Mail-Korrekturen. Alte Pakete nicht anschließend darüberkopieren.

1. Bestehende Datenbank und Uploads privat und wiederherstellbar sichern.
2. Beide neuen ZIPs herunterladen und entpacken.
3. Inhalt von Teil 1 im bestehenden GitHub-Repository-Hauptverzeichnis hochladen, gleichnamige Dateien ersetzen und committen.
4. Danach den Inhalt von Teil 2 einschließlich aller Unterordner ebenfalls ins Hauptverzeichnis hochladen und committen. Ordner wie `static`, `templates` und `freigegebene_daten` beibehalten. Nicht die ZIP-Dateien selbst hochladen.
5. Warten, bis Railway den letzten Commit mit beiden Teilen erfolgreich neu gebaut und deployt hat.
6. Website neu laden und als **Administrator** anmelden. Beim Laden werden sichere leere oder eindeutig passende Teilstrukturen ergänzt.
7. Auf der Startseite **Gebäude und Wohnungen** wählen – alternativ im Menü **Wohnungsspiegel**. Dort Jahr, Gebäude und Wohnung auswählen.

Wenn ein Prüfhinweis erscheint, dessen Wortlaut beziehungsweise einen Screenshot davon schicken. Dann sind die vorhandenen Akten nicht eindeutig und wurden deshalb nicht automatisch verändert.

## Nicht tun

- Kein neues Railway-Volume anlegen.
- Datenbank und Uploadordner nicht löschen oder ersetzen.
- Keine Reset-Skripte wie `reset_house_records.py` ausführen.
- Nicht alle Wohnungen manuell nochmals anlegen.
- `SECRET_KEY`, Domain, Resend-Variablen und laufende Zugänge unverändert lassen.
- Private Eigentümerlisten weiterhin ausschließlich über den geschützten Website-Import ergänzen, nicht auf GitHub.

## Falls ein Eigentümerkonto keine Gebäude sieht

Ein Eigentümerkonto sieht nur freigegebene zugeordnete Wohnungsakten und deren Gebäude. Eine neue Hausstruktur oder eine Kontaktliste gibt nicht automatisch Zugriff auf alle 72 Wohnungen. Fehlt die Kontozuordnung, muss der Administrator sie getrennt prüfen. Die automatische Ergänzung oben wird nur durch einen angemeldeten Administrator ausgelöst.

## Prüfung

151 automatisierte Tests in 13 isolierten Suiten sowie sieben synthetische Browserchecks bestanden. Neu geprüft: leere geschützte Installation, alle neun Gebäude mit je acht auswählbaren Wohnungen, Wohnung 16 an der richtigen Stelle, Wiederholung ohne Dubletten, Beibehaltung vorhandener IDs/Dokumentverweise/privater Felder, sichere Verknüpfung eindeutiger flacher Wohnungen und vollständiger Abbruch bei Widersprüchen. Ein Konto ohne Wohnungszuordnung erhält keine fremden Wohnungen.

Browserprüfung in Chromium mit mobiler Ansicht, kein physisches iPhone hier. Docker ist lokal nicht vorhanden; tatsächlichen Railway-Build prüfen. Dieses Paket wurde von uns noch nicht auf GitHub/Railway eingespielt; keine Live-Daten wurden verändert.
