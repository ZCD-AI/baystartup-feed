#!/usr/bin/env python3
"""
BayStartUP-Termine -> gefilterter iCal-Feed fuer den ZCD-Eventkalender.

Liest https://www.baystartup.de/termine aus, holt fuer jeden Termin die Detailseite
und uebernimmt nur:
  * Online-Termine (Zoom/Teams/...) aus der Kategorie "Startups"
  * Praesenz-Termine in Oberfranken und im Grossraum Nuernberg (Liste ORTE unten)

Ausgabe: docs/baystartup.ics (wird per GitHub Pages veroeffentlicht).
Nur Python-Standardbibliothek, keine Zusatzpakete noetig.
"""

import datetime as dt
import html
import re
import sys
import time
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from zoneinfo import ZoneInfo

# --------------------------------------------------------------------------
# Einstellungen - hier koennt ihr die Filter anpassen
# --------------------------------------------------------------------------

BASE = "https://www.baystartup.de"
LIST_URL = BASE + "/termine"

# Praesenz-Termine in diesen Orten kommen in den Kalender (Gross-/Kleinschreibung egal)
ORTE = [
    # Oberfranken
    "Coburg", "Rödental", "Bamberg", "Bayreuth", "Hof", "Kronach",
    "Lichtenfels", "Kulmbach", "Forchheim",
    # Grossraum Nuernberg
    "Nürnberg", "Erlangen", "Fürth",
]

# Online-Termine muessen eine dieser Kategorien haben
ONLINE_KATEGORIEN = ["Startups"]

# Woran ein Online-Termin erkannt wird (im Feld "Adresse")
ONLINE_MERKMALE = ["zoom.us", "teams.microsoft", "webex", "meet.google", "online"]

# Termine mit diesen Woertern im Titel werden nie uebernommen (leer lassen = keine Ausnahmen)
TITEL_AUSSCHLUSS = []

KALENDERNAME = "BayStartUP – Termine für das ZCD-Netzwerk"
AUSGABE = Path(__file__).parent / "docs" / "baystartup.ics"

TZ = ZoneInfo("Europe/Berlin")
USER_AGENT = "ZCD-Eventkalender-Feed/1.0 (+https://zcd.digital)"

# --------------------------------------------------------------------------


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept-Language": "de"})
    for versuch in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:  # noqa: BLE001
            if versuch == 2:
                raise
            print(f"  Fehler bei {url}: {e} - neuer Versuch", file=sys.stderr)
            time.sleep(3)
    return ""


class ListParser(HTMLParser):
    """Sammelt die <li class="event-item"> der Terminuebersicht."""

    def __init__(self):
        super().__init__()
        self.items = []
        self._cur = None
        self._in_info = 0
        self._span = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = a.get("class", "") or ""
        if tag == "li" and "event-item" in cls.split():
            self._cur = {
                "id": (a.get("id") or "").replace("event-", ""),
                "title": a.get("data-title", ""),
                "city": a.get("data-city", ""),
                "category": a.get("data-category", ""),
                "href": None,
                "info": [],
            }
        elif self._cur is not None:
            if tag == "a" and self._cur["href"] is None and "detailview" in (a.get("href") or ""):
                self._cur["href"] = urllib.parse.urljoin(BASE, a["href"])
            elif tag == "div" and "info" in cls.split():
                self._in_info = 1
            elif tag == "span" and self._in_info:
                self._span = ""

    def handle_data(self, data):
        if self._span is not None:
            self._span += data

    def handle_endtag(self, tag):
        if self._cur is None:
            return
        if tag == "span" and self._span is not None:
            self._cur["info"].append(" ".join(self._span.split()))
            self._span = None
        elif tag == "div" and self._in_info:
            self._in_info = 0
        elif tag == "li":
            if self._cur["href"]:
                self.items.append(self._cur)
            self._cur = None


def parse_detail(page: str) -> dict:
    """Liest die data-Attribute von <div class="eventdetail"> und den iCal-Link."""
    d = {}
    m = re.search(r'<div[^>]*class="eventdetail"[^>]*>', page)
    if m:
        for k, v in re.findall(r'data-([a-z]+)="([^"]*)"', m.group(0)):
            d[k] = html.unescape(v).strip()
    ics = re.search(r'href="data:text/calendar[^"]*"', page)
    if ics:
        raw = urllib.parse.unquote(html.unescape(ics.group(0)[6:-1]))
        for key in ("DTSTART", "DTEND"):
            mm = re.search(rf"^{key}:(\d{{8}}T\d{{6}}Z)\s*$", raw, re.M)
            if mm:
                d[key.lower()] = dt.datetime.strptime(mm.group(1), "%Y%m%dT%H%M%SZ").replace(tzinfo=dt.timezone.utc)
    if "dtstart" not in d and d.get("datum"):
        # Fallback: Datum + Uhrzeit aus den data-Attributen (lokale Zeit)
        tag = dt.datetime.strptime(d["datum"], "%d.%m.%Y").date()
        zeiten = re.findall(r"(\d{1,2}):(\d{2})", d.get("time", ""))
        if zeiten:
            h, mi = map(int, zeiten[0])
            d["dtstart"] = dt.datetime.combine(tag, dt.time(h, mi), TZ)
            if len(zeiten) > 1:
                h2, mi2 = map(int, zeiten[1])
                d["dtend"] = dt.datetime.combine(tag, dt.time(h2, mi2), TZ)
        else:
            d["dtstart"] = tag  # ganztaegig
    return d


def ist_online(loc: str) -> bool:
    l = loc.lower()
    return l.startswith("http") or any(m in l for m in ONLINE_MERKMALE)


def ort_passt(city: str, loc: str) -> str | None:
    text = f"{city} {loc}".lower()
    for o in ORTE:
        if re.search(rf"\b{re.escape(o.lower())}\b", text):
            return o
    return None


def kategorien(s: str) -> list[str]:
    return [k.strip() for k in s.split(",") if k.strip()]


def auswahl(item: dict, det: dict) -> str | None:
    """Gibt den Grund fuer die Aufnahme zurueck (oder None = nicht aufnehmen)."""
    titel = det.get("title") or item["title"]
    if any(w.lower() in titel.lower() for w in TITEL_AUSSCHLUSS):
        return None
    loc = det.get("location", "")
    city = det.get("city") or item["city"]
    kats = kategorien(det.get("category") or item["category"])
    if ist_online(loc) and not city:
        return "online" if any(k in kats for k in ONLINE_KATEGORIEN) else None
    ort = ort_passt(city, loc)
    return f"vor Ort: {ort}" if ort else None


# ---------------------------- iCal-Ausgabe ---------------------------------

def esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\r", "").replace("\n", "\\n")


def fold(line: str) -> str:
    """Zeilen nach RFC 5545 auf 75 Bytes umbrechen."""
    out, buf = [], b""
    for ch in line:
        b = ch.encode("utf-8")
        if len(buf) + len(b) > (75 if not out else 74):
            out.append(buf.decode("utf-8"))
            buf = b""
        buf += b
    out.append(buf.decode("utf-8"))
    return "\r\n ".join(out)


def ical_time(v) -> str:
    if isinstance(v, dt.datetime):
        return ":" + v.astimezone(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return ";VALUE=DATE:" + v.strftime("%Y%m%d")


def baue_ics(events: list[dict], zusatz: list[str] | None = None) -> str:
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    z = [
        "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Zukunft.Coburg.Digital//BayStartUP-Feed//DE",
        "CALSCALE:GREGORIAN", "METHOD:PUBLISH", f"X-WR-CALNAME:{esc(KALENDERNAME)}",
        "X-WR-TIMEZONE:Europe/Berlin", "REFRESH-INTERVAL;VALUE=DURATION:PT12H",
        "X-PUBLISHED-TTL:PT12H",
    ]
    for e in events:
        z += ["BEGIN:VEVENT", f"UID:baystartup-{e['id']}@zcd.digital", f"DTSTAMP:{now}",
              "DTSTART" + ical_time(e["start"])]
        if e.get("end"):
            z.append("DTEND" + ical_time(e["end"]))
        z += [f"SUMMARY:{esc(e['title'])}", f"LOCATION:{esc(e['location'])}",
              f"DESCRIPTION:{esc(e['description'])}", f"URL:{e['url']}",
              f"CATEGORIES:{esc(e['categories'])}", "END:VEVENT"]
    z += zusatz or []  # Partner-Termine (partner_termine.py), siehe README
    z.append("END:VCALENDAR")
    return "\r\n".join(fold(l) for l in z) + "\r\n"


def main(heute: dt.date | None = None) -> int:
    print("Lade Terminuebersicht ...")
    lp = ListParser()
    lp.feed(fetch(LIST_URL))
    print(f"  {len(lp.items)} Termine gefunden")
    if not lp.items:
        print("FEHLER: Keine Termine gefunden - hat sich die Seite geaendert?", file=sys.stderr)
        return 1

    heute = heute or dt.datetime.now(TZ).date()
    events = []
    for it in lp.items:
        try:
            det = parse_detail(fetch(it["href"]))
        except Exception as e:  # noqa: BLE001
            print(f"  uebersprungen ({e}): {it['title']}", file=sys.stderr)
            continue
        time.sleep(0.5)  # Server schonen
        if "dtstart" not in det:
            continue
        start = det["dtstart"]
        tag = start.astimezone(TZ).date() if isinstance(start, dt.datetime) else start
        if tag < heute:
            continue
        grund = auswahl(it, det)
        print(f"  {'+' if grund else '-'} {tag:%d.%m.%Y} {it['title'][:70]}" + (f"  [{grund}]" if grund else ""))
        if not grund:
            continue

        titel = det.get("title") or it["title"]
        loc = det.get("location", "")
        online = grund == "online"
        partner = it["info"][2] if len(it["info"]) > 2 else ""
        preis = det.get("price") or (it["info"][3] if len(it["info"]) > 3 else "")
        text = det.get("description", "")
        if len(text) > 1200:
            text = text[:1200].rsplit(" ", 1)[0] + " …"
        info = [f"Veranstaltung von BayStartUP{' mit ' + partner if partner and partner != 'BayStartUP' else ''}."]
        if preis:
            info.append(f"Teilnahme: {preis}.")
        if det.get("full"):
            info.append("Hinweis: laut BayStartUP ausgebucht.")
        info.append(f"Infos & Anmeldung: {it['href']}")
        events.append({
            "id": it["id"],
            "title": titel + (" (online)" if online and "online" not in titel.lower() else ""),
            "start": start,
            "end": det.get("dtend"),
            "location": "Online" if online else loc,
            "description": (text + "\n\n" if text else "") + "\n".join(info),
            "url": it["href"],
            "categories": "BayStartUP," + ("Online" if online else "Vor Ort"),
        })

    events.sort(key=lambda e: e["start"] if isinstance(e["start"], dt.datetime)
                else dt.datetime.combine(e["start"], dt.time(), TZ))
    AUSGABE.parent.mkdir(parents=True, exist_ok=True)
    import partner_termine  # Partner-Termine (z. B. IHK) mit in diesen Feed
    zusatz = partner_termine.vevents(partner_termine.TERMINE, heute)
    AUSGABE.write_text(baue_ics(events, zusatz), encoding="utf-8", newline="")
    print(f"\n{len(events)} Termine in {AUSGABE} geschrieben.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
