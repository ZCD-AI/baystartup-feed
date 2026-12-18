"""Tests fuer den Partner-Termine-Feed. Ausfuehren: python -m unittest discover tests"""
import datetime as dt
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import partner_termine as p  # noqa: E402


class PartnerTest(unittest.TestCase):
    def test_termine_gueltig(self):
        ids = set()
        for t in p.TERMINE:
            for k in ("id", "titel", "datum", "von", "bis", "veranstalter", "ort", "text", "link", "kategorien"):
                self.assertTrue(t.get(k), f"{t.get('id')}: Feld {k} fehlt")
            self.assertNotIn(t["id"], ids, "doppelte id")
            ids.add(t["id"])
            self.assertLess(p._zeit(t["datum"], t["von"]), p._zeit(t["datum"], t["bis"]))
            self.assertTrue(t["link"].startswith("https://"))

    def test_ics_und_vergangene_raus(self):
        ics = p.baue_ics(p.TERMINE, dt.date(2027, 2, 10))
        self.assertEqual(ics.count("BEGIN:VEVENT"), 4)
        self.assertIn("UID:ihk-aim-info-20270216@zcd.digital", ics)
        self.assertNotIn("20270202@", ics)
        # 16.02.2027 12:00 MEZ = 11:00 UTC
        self.assertIn("DTSTART:20270216T110000Z", ics)
        self.assertTrue(all(len(l.encode()) <= 75 for l in ics.split("\r\n")))


if __name__ == "__main__":
    unittest.main()
