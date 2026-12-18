#!/usr/bin/env python3
"""
Partner-Termine -> iCal-Feed fuer den ZCD-Eventkalender.

Fuer einzelne Termine von Partnern (z. B. IHK zu Coburg), die im Kalender auf
zcd.digital erscheinen sollen, aber kein eigenes ZCD-/Eventbrite-Event sind.
Jeder Termin verlinkt auf die Anmeldeseite des Partners.

Neuen Termin eintragen: unten in TERMINE einen Block kopieren und anpassen.
Nach dem Speichern laeuft das Update automatisch (GitHub Actions).
Vergangene Termine fallen automatisch aus dem Feed.

Ausgabe: docs/partner-termine.ics
"""

import datetime as dt
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

from baystartup_feed import esc, fold, ical_time

TZ = ZoneInfo("Europe/Berlin")
KALENDERNAME = "Partner-Termine für das ZCD-Netzwerk"
AUSGABE = Path(__file__).parent / "docs" / "partner-termine.ics"

_IHK_AIM = "https://www.ihk.de/coburg/system/veranstaltungssuche/vstdetail-antrago/5874724/{0}?terminId={0}"
_AIM_TEXT = (
    "Kostenlose Info-Session der IHK zu Coburg zum Zertifikatslehrgang AI Innovation Manager (IHK): "
    "Inhalte, Ablauf und Mehrwert für dein Unternehmen, danach offene Fragerunde.\n\n"
    "Hybrid: online via Zoom oder vor Ort in der Alten Kühlhalle, Schlachthofstr. 1, 96450 Coburg.\n"
    "Anmeldung über die IHK zu Coburg (bis zum Vortag), dort gibt es auch den Zoom-Link.\n\n"
    "Mehr zum Lehrgang: https://zcd.digital/ai-innovation-manager"
)

_ZCD_AIM = "https://zcd.digital/ai-innovation-manager#termine"
_KURS_TEXT = (
    "Auftakt des IHK-Zertifikatslehrgangs AI Innovation Manager (IHK), vor Ort in der IHK zu Coburg.\n\n"
    "Zeitraum: {zeitraum}. Live-Sessions online, dienstags 16:30 – 18:00 Uhr.\n"
    "Workshop-Tage in der Digitalen Manufaktur Rödental (freitags, 9 – 17 Uhr): {ws}.\n"
    "Präsentation der Projektarbeiten in der IHK zu Coburg: {praes}.\n"
    "2.900 € pro Teilnehmer:in, Buchung über die IHK zu Coburg."
)

# --------------------------------------------------------------------------
# Termine - hier eintragen (Datum JJJJ-MM-TT, Uhrzeit HH:MM, deutsche Zeit)
# --------------------------------------------------------------------------
TERMINE = [
    dict(id="ihk-aim-info-20270202", titel="Info-Session: AI Innovation Manager (IHK)",
         datum="2027-02-02", von="12:00", bis="13:00", veranstalter="IHK zu Coburg",
         ort="Hybrid: Online (Zoom) oder Alte Kühlhalle, Schlachthofstr. 1, 96450 Coburg",
         text=_AIM_TEXT, link=_IHK_AIM.format(13879), kategorien="IHK,Hybrid"),
    dict(id="ihk-aim-info-20270209", titel="Info-Session: AI Innovation Manager (IHK)",
         datum="2027-02-09", von="17:00", bis="18:00", veranstalter="IHK zu Coburg",
         ort="Hybrid: Online (Zoom) oder Alte Kühlhalle, Schlachthofstr. 1, 96450 Coburg",
         text=_AIM_TEXT, link=_IHK_AIM.format(13880), kategorien="IHK,Hybrid"),
    # Link fuer den 16.02. noch offen (13881 existiert bei der IHK nicht) -> vorerst Seite vom 02.02.
    dict(id="ihk-aim-info-20270216", titel="Info-Session: AI Innovation Manager (IHK)",
         datum="2027-02-16", von="12:00", bis="13:00", veranstalter="IHK zu Coburg",
         ort="Hybrid: Online (Zoom) oder Alte Kühlhalle, Schlachthofstr. 1, 96450 Coburg",
         text=_AIM_TEXT, link=_IHK_AIM.format(13879), kategorien="IHK,Hybrid"),
    dict(id="ihk-aim-info-20270223", titel="Info-Session: AI Innovation Manager (IHK)",
         datum="2027-02-23", von="17:00", bis="18:00", veranstalter="IHK zu Coburg",
         ort="Hybrid: Online (Zoom) oder Alte Kühlhalle, Schlachthofstr. 1, 96450 Coburg",
         text=_AIM_TEXT, link=_IHK_AIM.format(13882), kategorien="IHK,Hybrid"),

    # Lehrgang AI Innovation Manager 2027 - Auftakt-Termine.
    # TODO: IHK-Anmeldelinks folgen; bis dahin Link auf die ZCD-Seite.
    dict(id="ihk-aim-kurs-2027-q2", titel="Start: AI Innovation Manager (IHK) – Durchgang Frühjahr",
         datum="2027-04-06", von="16:30", bis="18:00", veranstalter="IHK zu Coburg",
         ort="IHK zu Coburg, Schloßplatz 5, 96450 Coburg",
         text=_KURS_TEXT.format(zeitraum="06.04. – 08.07.2027", ws="14.05. und 25.06.2027",
                                praes="06./08.07.2027"),
         link=_ZCD_AIM, kategorien="IHK,Weiterbildung"),
    dict(id="ihk-aim-kurs-2027-q4", titel="Start: AI Innovation Manager (IHK) – Durchgang Herbst",
         datum="2027-10-05", von="16:30", bis="18:00", veranstalter="IHK zu Coburg",
         ort="IHK zu Coburg, Schloßplatz 5, 96450 Coburg",
         text=_KURS_TEXT.format(zeitraum="05.10. – 15.12.2027", ws="12.11. und 10.12.2027",
                                praes="14./15.12.2027"),
         link=_ZCD_AIM, kategorien="IHK,Weiterbildung"),
]
# --------------------------------------------------------------------------


def _zeit(datum: str, uhr: str) -> dt.datetime:
    return dt.datetime.combine(dt.date.fromisoformat(datum), dt.time.fromisoformat(uhr), TZ)


def vevents(termine: list[dict], heute: dt.date) -> list[str]:
    """VEVENT-Zeilen (ungefaltet) fuer alle kommenden Termine."""
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    z = []
    for t in sorted(termine, key=lambda t: (t["datum"], t["von"])):
        if dt.date.fromisoformat(t["datum"]) < heute:
            continue
        beschreibung = f"{t['text']}\n\nVeranstalter: {t['veranstalter']}\nInfos & Anmeldung: {t['link']}"
        z += ["BEGIN:VEVENT", f"UID:{t['id']}@zcd.digital", f"DTSTAMP:{now}",
              "DTSTART" + ical_time(_zeit(t["datum"], t["von"])),
              "DTEND" + ical_time(_zeit(t["datum"], t["bis"])),
              f"SUMMARY:{esc(t['titel'])}", f"LOCATION:{esc(t['ort'])}",
              f"DESCRIPTION:{esc(beschreibung)}", f"URL:{t['link']}",
              f"CATEGORIES:{esc(t['kategorien'])}", "END:VEVENT"]
    return z


def baue_ics(termine: list[dict], heute: dt.date) -> str:
    z = [
        "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Zukunft.Coburg.Digital//Partner-Termine//DE",
        "CALSCALE:GREGORIAN", "METHOD:PUBLISH", f"X-WR-CALNAME:{esc(KALENDERNAME)}",
        "X-WR-TIMEZONE:Europe/Berlin", "REFRESH-INTERVAL;VALUE=DURATION:PT12H",
        "X-PUBLISHED-TTL:PT12H",
    ]
    z += vevents(termine, heute)
    z.append("END:VCALENDAR")
    return "\r\n".join(fold(l) for l in z) + "\r\n"


def main(heute: dt.date | None = None) -> int:
    heute = heute or dt.datetime.now(TZ).date()
    AUSGABE.parent.mkdir(parents=True, exist_ok=True)
    ics = baue_ics(TERMINE, heute)
    AUSGABE.write_text(ics, encoding="utf-8", newline="")
    print(f"{ics.count('BEGIN:VEVENT')} Partner-Termine in {AUSGABE} geschrieben.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
