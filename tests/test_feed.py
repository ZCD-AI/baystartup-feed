"""Tests mit echten (gekuerzten) Daten von baystartup.de. Ausfuehren: python -m unittest discover tests"""
import datetime as dt
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import baystartup_feed as f  # noqa: E402
from fixtures import CASES, DETAIL_ICS, LIST_HTML  # noqa: E402


class FeedTest(unittest.TestCase):
    def test_liste(self):
        p = f.ListParser()
        p.feed(LIST_HTML)
        self.assertEqual(len(p.items), 2)
        it = p.items[1]
        self.assertEqual(it["id"], "3f025dccb2ef47749d30d665c11b469e")
        self.assertEqual(it["city"], "")
        self.assertEqual(it["info"][2], "Versicherungskammer Bayern")
        self.assertTrue(it["href"].startswith("https://www.baystartup.de/termine/detailview/"))

    def test_detail_mit_ical(self):
        det = f.parse_detail(DETAIL_ICS)
        self.assertEqual(det["dtstart"], dt.datetime(2026, 12, 4, 12, 30, tzinfo=dt.timezone.utc))
        self.assertEqual(det["dtend"], dt.datetime(2026, 12, 4, 13, 30, tzinfo=dt.timezone.utc))
        self.assertEqual(det["description"], "Kurzbeschreibung & mehr")

    def test_fallback_zeiten(self):
        det = f.parse_detail(CASES[0][1])
        self.assertEqual(det["dtstart"], dt.datetime(2026, 12, 10, 18, 0, tzinfo=f.TZ))
        self.assertEqual(det["dtend"].hour, 20)

    def test_filter(self):
        for erwartet, html_ in CASES:
            det = f.parse_detail(html_)
            item = {"title": det["title"], "city": det["city"], "category": det["category"]}
            with self.subTest(det["title"]):
                self.assertEqual(bool(f.auswahl(item, det)), erwartet)

    def test_ics_gesamt(self):
        heute = dt.date(2026, 12, 1)
        list_html = LIST_HTML

        def fake_fetch(url):
            if url == f.LIST_URL:
                return list_html
            return DETAIL_ICS if "3f025dcc" in url else CASES[6][1].replace("03.12.2026", "05.12.2026")

        out = Path(__file__).parent / "_out.ics"
        with mock.patch.object(f, "fetch", fake_fetch), mock.patch.object(f, "AUSGABE", out), \
                mock.patch.object(f.time, "sleep", lambda s: None):
            self.assertEqual(f.main(heute), 0)
        ics = out.read_bytes().decode("utf-8")
        out.unlink()
        self.assertIn("BEGIN:VCALENDAR", ics)
        import partner_termine
        n_partner = len([t for t in partner_termine.TERMINE if dt.date.fromisoformat(t["datum"]) >= heute])
        self.assertEqual(ics.count("BEGIN:VEVENT"), 1 + n_partner)  # Online-Tutorial + Partner-Termine
        self.assertIn("UID:ihk-aim-info-20270202@zcd.digital", ics)
        self.assertIn("SUMMARY:Tutorial: Goodies oder Mitarbeiter-Benefits im Startup (online)", ics)
        self.assertIn("DTSTART:20261204T123000Z", ics)
        self.assertIn("UID:baystartup-3f025dccb2ef47749d30d665c11b469e@zcd.digital", ics)
        for line in ics.split("\r\n"):
            self.assertLessEqual(len(line.encode("utf-8")), 75, line)


if __name__ == "__main__":
    unittest.main()
