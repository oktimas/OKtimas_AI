"""Offline tests — batch 33 (Movebank #260, ROR API #240)."""
from __future__ import annotations

import json
import unittest

from brain import movebank_integration as movebank
from brain import ror_integration as ror

TRACKS = """event-id,timestamp,location-long,location-lat,individual-local-identifier
1,2024-01-01 00:00:00,74.00,31.00,wolf-1
2,2024-01-01 01:00:00,74.01,31.00,wolf-1
3,2024-01-01 02:00:00,74.02,31.00,wolf-2
4,2024-01-01 03:00:00,74.03,31.00,wolf-2
5,2024-01-01 04:00:00,,,bad-row
"""

ROR_DATA = {"items": [
    {"id": "https://ror.org/01", "types": ["education"],
     "names": [{"value": "Alpha University", "types": ["ror_display"]},
               {"value": "AU", "types": ["acronym"]}],
     "locations": [{"geonames_details": {"country_name": "Pakistan", "name": "Karachi"}}],
     "links": [{"type": "website", "value": "https://alpha.edu"}],
     "established": 1990},
    {"id": "https://ror.org/02", "types": ["government"],
     "names": [{"value": "Ministry of Science", "types": ["ror_display"]}],
     "locations": [{"geonames_details": {"country_name": "Pakistan", "name": "Islamabad"}}]},
    {"id": "https://ror.org/03", "name": "Beta Labs", "types": ["company"],
     "country": {"country_name": "United States", "country_code": "US"},
     "acronyms": ["BL"]},
]}


class MovebankTests(unittest.TestCase):
    def test_parse_tracks(self) -> None:
        out = movebank.parse_tracks(TRACKS)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["rows"], 4)
        self.assertEqual(out["individuals"], 2)
        by_id = {t["individual"]: t for t in out["tracks"]}
        wolf1 = by_id["wolf-1"]
        self.assertEqual(wolf1["points"], 2)
        self.assertAlmostEqual(wolf1["distance_km"], 0.95, places=1)
        self.assertEqual(wolf1["duration_hours"], 1.0)
        self.assertAlmostEqual(wolf1["avg_speed_kmh"], 0.95, places=1)
        self.assertEqual(wolf1["start"], "2024-01-01T00:00:00")
        self.assertEqual(wolf1["end"], "2024-01-01T01:00:00")

    def test_haversine(self) -> None:
        d = movebank.haversine_km(31.0, 74.0, 31.0, 74.01)
        self.assertGreater(d, 0.9)
        self.assertLess(d, 1.0)
        self.assertEqual(movebank.haversine_km(0, 0, 0, 0), 0.0)

    def test_errors(self) -> None:
        self.assertFalse(movebank.parse_tracks("a,b\n1,2\n")["ok"])
        self.assertFalse(movebank.parse_tracks(None)["ok"])


class RorTests(unittest.TestCase):
    def test_parse(self) -> None:
        out = ror.parse_organizations(json.dumps(ROR_DATA))
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["count"], 3)
        orgs = out["organizations"]
        alpha = orgs[0]
        self.assertEqual(alpha["name"], "Alpha University")
        self.assertEqual(alpha["acronyms"], ["AU"])
        self.assertEqual(alpha["country"], "Pakistan")
        self.assertEqual(alpha["city"], "Karachi")
        self.assertEqual(alpha["website"], "https://alpha.edu")
        beta = orgs[2]
        self.assertEqual(beta["name"], "Beta Labs")
        self.assertEqual(beta["country"], "United States")
        self.assertEqual(beta["acronyms"], ["BL"])

    def test_filter(self) -> None:
        orgs = ror.parse_organizations(ROR_DATA)["organizations"]
        pk = ror.filter_organizations(orgs, country="Pakistan")
        self.assertEqual(pk["count"], 2)
        edu = ror.filter_organizations(orgs, org_type="education")
        self.assertEqual(edu["count"], 1)
        au = ror.filter_organizations(orgs, query="au")
        self.assertEqual(au["count"], 1)
        self.assertEqual(au["organizations"][0]["name"], "Alpha University")

    def test_summary(self) -> None:
        orgs = ror.parse_organizations(ROR_DATA)["organizations"]
        out = ror.summarize(orgs)
        self.assertEqual(out["total"], 3)
        self.assertEqual(out["by_country"][0], {"value": "Pakistan", "count": 2})
        types = {row["value"]: row["count"] for row in out["by_type"]}
        self.assertEqual(types["education"], 1)

    def test_errors(self) -> None:
        self.assertFalse(ror.parse_organizations("not json")["ok"])
        self.assertFalse(ror.parse_organizations(42)["ok"])
        self.assertFalse(ror.summarize("nope")["ok"])


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertIn("none declared", movebank.info()["license"])
        self.assertEqual(ror.info()["license"], "MIT")


if __name__ == "__main__":
    unittest.main()
