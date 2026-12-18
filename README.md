# BayStartUP-Feed für den ZCD-Eventkalender

Holt einmal täglich die Termine von https://www.baystartup.de/termine, filtert sie und stellt
sie als Kalender-Abo (iCal) bereit. Der Eventkalender auf zcd.digital (EventsCalendar.co)
liest dieses Abo als zusätzliche Quelle ein. Neue Termine erscheinen damit automatisch.

**Was in den Kalender kommt**
- Online-Termine (Zoom o. ä.) aus der BayStartUP-Kategorie „Startups“, z. B. die Tutorials und Q&A-Sessions
- Präsenz-Termine in Coburg, Rödental, Bamberg, Bayreuth, Hof, Kronach, Lichtenfels, Kulmbach,
  Forchheim, Nürnberg, Erlangen und Fürth
- Nur zukünftige Termine. Jeder Termin verlinkt auf die BayStartUP-Seite zur Anmeldung.

Filter anpassen: oben in `baystartup_feed.py` die Listen `ORTE`, `ONLINE_KATEGORIEN` und
`TITEL_AUSSCHLUSS` ändern (z. B. `TITEL_AUSSCHLUSS = ["English Tutorial"]`). Nach dem Speichern
läuft das Update automatisch.

## Einrichtung (einmalig, ca. 10 Minuten)

1. **GitHub-Konto** anlegen bzw. anmelden: https://github.com
2. **Neues Repository** anlegen: oben rechts „+“ → „New repository“
   - Name z. B. `baystartup-feed`, Sichtbarkeit **Public** (nötig für die kostenlose Veröffentlichung)
   - „Create repository“
3. **Dateien hochladen:** im neuen Repository „uploading an existing file“ anklicken und den
   **Inhalt** des entpackten Ordners hineinziehen, also `baystartup_feed.py`, `README.md` und die Ordner
   `docs`, `tests` und `.github`. Danach „Commit changes“.
   - Hinweis: Der Ordner `.github` ist auf dem Mac versteckt. Im Finder mit `Cmd + Shift + .`
     einblenden. Alternativ die Workflow-Datei separat anlegen: „Add file“ → „Create new file“,
     Name `.github/workflows/feed.yml`, Inhalt aus der Datei kopieren.
4. **Schreibrechte für den Automatismus:** Settings → Actions → General → ganz unten
   „Workflow permissions“ → **Read and write permissions** → Save.
5. **Ersten Lauf starten:** Reiter „Actions“ → „BayStartUP-Feed aktualisieren“ → „Run workflow“.
   Nach ca. 1–2 Minuten liegt `docs/baystartup.ics` im Repository.
6. **Veröffentlichen:** Settings → Pages → „Build and deployment“ → Source „Deploy from a branch“,
   Branch `main`, Ordner `/docs` → Save. Nach 1–2 Minuten ist der Feed erreichbar unter
   `https://<github-name>.github.io/baystartup-feed/baystartup.ics`
7. **In den Eventkalender einbinden:** im Dashboard von EventsCalendar.co beim ZCD-Kalender
   eine neue Quelle bzw. „Sync“ hinzufügen → **iCal / iCalendar-Feed** → die Adresse aus Schritt 6
   eintragen. Optional eine eigene Farbe oder Kategorie „BayStartUP“ vergeben.

## Gut zu wissen
- Das Update läuft täglich gegen 5 Uhr. Manuell geht es jederzeit über „Actions“ → „Run workflow“.
- Wenn BayStartUP seine Website umbaut, kann der Abruf fehlschlagen. GitHub schickt dann eine
  E-Mail. Der zuletzt erzeugte Feed bleibt so lange erhalten.
- `docs/zuletzt-aktualisiert.txt` zeigt den letzten erfolgreichen Lauf.

## Partner-Termine (z. B. IHK)

Für einzelne Termine von Partnern, die im ZCD-Kalender erscheinen sollen, aber kein eigenes
ZCD-Event sind (keine Eventbrite-Anmeldung). Die Termine stehen von Hand in `partner_termine.py`
in der Liste `TERMINE`. Jeder Termin verlinkt auf die Anmeldeseite des Partners.

- **Neuen Termin eintragen:** in `partner_termine.py` einen Block in `TERMINE` kopieren und
  Datum, Uhrzeit, Titel und Link anpassen. Die `id` muss eindeutig sein. Nach dem Speichern
  („Commit changes“) läuft das Update automatisch.
- Vergangene Termine fallen beim täglichen Lauf automatisch aus dem Feed.
- Die Partner-Termine werden automatisch mit in `baystartup.ics` geschrieben. Diesen Feed ruft
  EventsCalendar.co bereits ab, es ist also keine zusätzliche Quelle nötig. (Eine eigene Quelle mit
  `partner-termine.ics` wurde von EventsCalendar nicht eingelesen und ist deshalb wieder entfernt.)
- Zusätzlich gibt es den Partner-Feed einzeln: `https://zcd-ai.github.io/baystartup-feed/partner-termine.ics`
