"""Offline tests — citizen-science batch 5 (OpenAQ #321, iNaturalist #254, GBIF #257)."""
from __future__ import annotations

import unittest

from brain import gbif_integration as gbif
from brain import inaturalist_integration as inat
from brain import openaq_integration as aq

OBS = [
    {"id": 1, "taxon": {"name": "Passer domesticus", "preferred_common_name": "House Sparrow"},
     "observed_on": "2024-03-01", "quality_grade": "research",
     "place_guess": "Karachi", "user": {"login": "hassan"}},
    {"id": 2, "taxon": {"name": "Passer domesticus"}, "observed_on": "2024-03-05"},
    {"id": 3, "taxon": {"name": "Ficus religiosa"}, "observed_on": "2024-02-20"},
    {"id": 4, "species_guess": "Unknown bird", "observed_on_string": "2024-01-15"},
]

OCC = [
    {"key": 1, "scientificName": "Passer domesticus", "country": "PK", "year": 2020,
     "basisOfRecord": "HUMAN_OBSERVATION"},
    {"key": 2, "scientificName": "Passer domesticus", "country": "PK", "year": 2021,
     "basisOfRecord": "HUMAN_OBSERVATION"},
    {"key": 3, "scientificName": "Ficus religiosa", "country": "IN", "year": 2021,
     "basisOfRecord": "PRESERVED_SPECIMEN"},
]


class OpenAQTests(unittest.TestCase):
    def test_url(self) -> None:
        out = aq.api_url("https://api.openaq.org", "/v2/measurements",
                         {"parameter": "pm25", "limit": 10})
        self.assertTrue(out["ok"], out)
        self.assertIn("parameter=pm25", out["url"])
        self.assertFalse(aq.api_url("http://insecure")["ok"])

    def test_measure(self) -> None:
        rec = aq.normalize_measurement({"parameter": "pm25", "value": 35.4,
                                        "unit": "µg/m³", "city": "Karachi", "country": "PK"})
        self.assertEqual(rec["parameter"], "pm25")
        self.assertEqual(rec["value"], 35.4)
        self.assertFalse(aq.tool_measure("bad")["ok"])

    def test_aqi_math(self) -> None:
        self.assertEqual(aq.pm_aqi("pm25", 0)["aqi"], 0)
        self.assertEqual(aq.pm_aqi("pm25", 12.0)["aqi"], 50)
        self.assertEqual(aq.pm_aqi("pm25", 35.4)["aqi"], 100)
        self.assertEqual(aq.pm_aqi("pm25", 55.4)["aqi"], 150)
        self.assertEqual(aq.pm_aqi("pm10", 54)["aqi"], 50)
        level = aq.pm_aqi("pm25", 200)["level"]
        self.assertIn("Very Unhealthy", level)
        self.assertFalse(aq.pm_aqi("so2", 10)["ok"])


class INaturalistTests(unittest.TestCase):
    def test_normalize(self) -> None:
        rec = inat.normalize_observation(OBS[0])
        self.assertEqual(rec["species"], "Passer domesticus")
        self.assertEqual(rec["common_name"], "House Sparrow")
        self.assertEqual(rec["observed_on"], "2024-03-01")
        self.assertEqual(rec["user"], "hassan")
        self.assertFalse(inat.tool_normalize("bad")["ok"])

    def test_species_ranking(self) -> None:
        out = inat.species_ranking(OBS)
        self.assertEqual(out["total"], 4)
        self.assertEqual(out["species"][0], {"name": "Passer domesticus", "count": 2})
        self.assertEqual(out["unique_species"], 3)

    def test_date_range(self) -> None:
        out = inat.date_range(OBS)
        self.assertEqual(out["earliest"], "2024-01-15")
        self.assertEqual(out["latest"], "2024-03-05")
        self.assertEqual(out["count"], 4)


class GbifTests(unittest.TestCase):
    def test_url(self) -> None:
        out = gbif.search_url(params={"country": "PK", "limit": 20})
        self.assertTrue(out["ok"], out)
        self.assertIn("/v1/occurrence/search?country=PK&limit=20", out["url"])
        self.assertFalse(gbif.search_url(base="http://x")["ok"])
        self.assertFalse(gbif.search_url(path="/search")["ok"])

    def test_record(self) -> None:
        rec = gbif.normalize_occurrence(OCC[0])
        self.assertEqual(rec["scientific_name"], "Passer domesticus")
        self.assertEqual(rec["year"], 2020)
        self.assertFalse(gbif.tool_record("bad")["ok"])

    def test_counts(self) -> None:
        by_country = gbif.counts(OCC, "country")
        self.assertEqual(by_country["values"][0], {"value": "PK", "count": 2})
        self.assertEqual(by_country["distinct"], 2)
        by_species = gbif.counts(OCC, "scientific_name")
        self.assertEqual(by_species["values"][0]["count"], 2)
        self.assertFalse(gbif.counts(OCC, "nope")["ok"])


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertEqual(inat.info()["license"], "MIT")
        self.assertEqual(gbif.info()["license"], "Apache-2.0")
        self.assertIn("unverified", aq.info()["license"])


if __name__ == "__main__":
    unittest.main()
