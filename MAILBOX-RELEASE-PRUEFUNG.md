# Freigabeprüfung · Startlogo und eigene Postfächer

Stand 01.12.2026 · Asset-Version `mailbox-start-1`.

- 235 synthetische Backendtests in 18 getrennten Suiten bestanden; darunter 25 neue Postfach-/Adressbuchtests.
- 12 Chromium-Browserprüfungen bestanden, einschließlich sämtlicher bisheriger UI-Regressionsprüfungen.
- Neuer Browserlauf: Startlogo, Zugangsschutz-Einstieg, explizite gemeinsame Freigabe, CSV-Vorschau samt gesonderter Bestätigung gestrichener Einträge, Kontakt korrigieren/anlegen/entfernen, Eigentümersicht ohne Adminrechte, Suche/Auswahl, eigene WEB.DE-Verbindung mit simuliertem Transport, Dateien hinzufügen/entfernen, Versandvorschau, bewusste Versandbestätigung und lokale Trennung.
- Mailboxansicht bei 320/390/768/1440 px ohne horizontalen Seitenüberlauf geprüft; keine erfassten JavaScript- oder CSP-Verstöße im Mailbox-Browserlauf.
- Backend: getrennte Benutzer, management-/gastgesperrte Routen, CSRF, verschlüsselte Geheimnisse und Entwürfe, OAuth PKCE/Browserbindung/Ablauf/Einmaligkeit, simulierte Token-Erneuerung, BCC-Anbieteradapter, unklarer Versand ohne Wiederholung, erneute Empfänger-/Verbindungsprüfung, private Vorschau gesperrt, sofortige Bereinigung bei Konto-/Parteientfernung. Ein während einer Anbieteranfrage entferntes Konto kann keine neuen Postfachdaten hinterlegen.
- Python- und JavaScript-Syntaxprüfung bestanden.
- Repository-Scanner prüft den final gestagten Dateistand; Paketbau prüft Dateiidentität und Ausschluss der privaten Importadressen.

**Prüfgrenzen:** Anbieteraufrufe wurden simuliert. Kein echtes OAuth-Konto, keine echte SMTP-Anmeldung, keine Nachricht, Einladung oder Aktivierung. Kein Deployment und kein Test der ausgehenden SMTP-Erreichbarkeit auf dem produktiven Hosting. Keine physischen iOS-/Android-Geräte geprüft. Formatprüfung ist kein Virenscanner; Verschlüsselung ist keine Ende-zu-Ende-Verschlüsselung. Ein Docker-Neubau wurde in dieser Umgebung nicht ausgeführt; die CI enthält weiterhin den Docker-Buildtest.

Installation und Anbieterregistrierung: [STARTLOGO-UND-EIGENES-POSTFACH.md](STARTLOGO-UND-EIGENES-POSTFACH.md). Private Quellen und Importdateien sind nicht Teil des Programmpakets.
