> **Aktuelles vollständiges Update:** `PREMIUM-FEINSCHLIFF-UPDATE.md` ergänzt Sprachnachrichten, Dokumentensuche, Kalender/Rechner und Sammelfreigabe bestehender Konten. Bereits eingerichtete Verwaltungszugänge bleiben erhalten; diese Anleitung nur für weitere neue Verwaltungszugänge verwenden.

# Nur Dateien ersetzen – Hausverwaltung ohne Terminal einrichten

Dieses vollständige Update enthält die bisherige Premium-Version plus die Einrichtung einer Hausverwaltung direkt im Programm. Kein Python-Befehl und keine Railway-SSH-Sitzung nötig.

## 1. Programmdateien ersetzen

1. Bestehende Datenbank und Uploads regulär sichern.
2. Beide neuen Teilarchive entpacken.
3. Den Inhalt von Teil 1 ins Hauptverzeichnis des bestehenden GitHub-Repositories hochladen und vorhandene Programmdateien ersetzen.
4. Den Inhalt von Teil 2 ebenfalls ins Hauptverzeichnis hochladen; vorhandene Ordner zusammenführen und Dateien ersetzen. Nicht die ZIP-Dateien selbst hochladen.
5. Beide Teile derselben Veröffentlichung verwenden. Auch `static`, `templates`, `scripts` und `.github` übernehmen.
6. Erfolgreiches Deployment abwarten, dann die Website neu laden, gegebenenfalls einmal mit geleertem Browsercache. Die Asset-Version wurde geändert.

**Nicht ersetzen oder löschen:** Datenbank, Uploadspeicher/Railway-Volume, DATA_DIR, vorhandene Konten, Umgebungsvariablen oder Schlüssel. Dieses Paket enthält weder echte Konten noch voreingestellte Passwörter oder private Anmeldeadressen. Der Start ergänzt nur eine Tabelle für befristete Verwaltungsfreigaben; es wird kein vorhandener Benutzer verändert und kein Zugang automatisch erstellt.

## 2. Hausverwaltung im Programm freigeben

1. Mit deinem bestehenden Administrationskonto anmelden.
2. Links **Zugangsschutz** öffnen.
3. Oben **Hausverwaltung hinzufügen** wählen.
4. Namen und tatsächlich geprüfte E-Mail-Adresse der Verwaltung eintragen.
5. Verwaltungsberechtigung, Empfänger und Postfachkontrolle über einen bekannten Kontaktweg prüfen und die Bestätigung setzen.
6. **Zur Aktivierung freigeben** drücken.

Die Freigabe gilt **sieben Tage**. Sie erstellt noch kein Konto, setzt kein Passwort und verschickt noch keine E-Mail. Anschließend wird ein allgemeiner Aktivierungslink angezeigt, den du der geprüften Verwaltung persönlich weitergeben kannst.

**Bestehende Konten werden niemals überschrieben.** Ist die Adresse bereits für dein Admin- oder ein Eigentümerkonto verwendet bzw. für einen Eigentümerzugang freigegeben, stoppt der Vorgang mit einer verständlichen Meldung. Dann eine separate geprüfte E-Mail-Adresse für die Verwaltung verwenden. Ein vorhandenes Verwaltungskonto meldet sich direkt an; es wird nicht neu erstellt.

Noch nicht aktivierte Freigaben stehen unter „Noch nicht aktivierte Freigaben“. Dort können sie zurückgenommen werden. Eine erneute Freigabe verlängert den Zeitraum, macht aber bereits angeforderte Aktivierungscodes ungültig. Bestehende Konten sperrst du weiterhin unter „Konten verwalten“.

## 3. Verwaltung setzt ihr eigenes Passwort

Die Verwaltung öffnet den angezeigten Link **abgemeldet oder im eigenen Browser**. Auf der bestehenden Domain lautet die allgemeine Aktivierungsseite nach Installation:

`https://www.hauskreis-24.de/?portal=management&activate=1`

Alternativ: Anmeldeeingang **Hausverwaltung → Hausverwaltungszugang aktivieren**.

1. Zuvor von dir freigegebene E-Mail-Adresse eingeben.
2. Eigenes Passwort mit mindestens 14 Zeichen festlegen.
3. Nutzungsbedingungen bestätigen und Datenschutzhinweise lesen.
4. **Aktivierungscode anfordern** wählen.
5. Den neuen achtstelligen Code aus dem freigegebenen Postfach eingeben.

Erst nach gültiger E-Mail-Bestätigung entsteht das eingeschränkte Verwaltungskonto. Der Code gilt zehn Minuten, maximal fünf Versuche und nur im anfordernden Browser. Zurückgenommene/abgelaufene Freigaben oder Codes funktionieren nicht. Unbekannte Adressen erhalten keine echte Aktivierungs-E-Mail. Eine Auswahl auf der Anmeldeseite vergibt keine Rolle.

Der allgemeine Link enthält kein Geheimnis und ist allein kein Zugang. Passwörter oder Sicherheitscodes nicht im Chat, auf GitHub oder in Gemeinschaftsdokumenten teilen. Bei späteren Anmeldungen bleiben Passwort plus neuer E-Mail-Code erforderlich. E-Mail-Versand muss auf der bestehenden Installation funktionsfähig eingerichtet sein; keine Sicherheitsumgehung bei Versandfehlern.

## Rechte unverändert streng

Die Hausverwaltung kann ausschließlich gemeinschaftliche PDF-Rechnungen einreichen, eigene eingereichte PDF-Rechnungen ansehen/herunterladen und den eigenen Prüfstatus lesen. Keine fremden Dateien, Eigentümerdaten, Chats, Abstimmungen, Finanzänderungen, Prüfvermerke oder Löschrechte. Die Administration prüft Rechnungen unter **Dokumente → Rechnungsprüfung**. Uploads erhöhen niemals automatisch die Jahreskosten.

Der Themenchat mit Papierflieger-Sendetaste, die neue Anmeldung, PDF-Schließsteuerung, Finanzübersichten und die sichere Struktur von neun Häusern mit 72 Wohnungen sind enthalten. Eigentümer-, Datei- und Finanzdaten bleiben erhalten.

## Lokale Prüfung und Bereitstellung

195 Tests in 16 isolierten Testsuiten und zehn synthetische Browserprüfungen bestanden. Zusätzlich Python-/JavaScript-Syntax und Repository-Datenschutzprüfung. Die neue Prüfung deckt insbesondere Adminfreigabe ohne Terminal, Schutz bestehender Konten, Passwort-Selbsteinrichtung, E-Mail-OTP, Ablauf/Rücknahme und eingeschränkte Rechte ab. Kein echter Mailversand und kein echtes Konto angelegt.

**Noch nicht auf deiner laufenden Website installiert.** Nur nach vollständigem Dateiaustausch und erfolgreichem Deployment erscheint die neue Schaltfläche. Die früher beschriebene Terminaleinrichtung ist dafür nicht mehr erforderlich.
