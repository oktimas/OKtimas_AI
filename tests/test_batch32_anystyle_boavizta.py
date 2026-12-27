"""Offline tests — batch 32 (AnyStyle #235, Boavizta #288)."""
from __future__ import annotations

import unittest

from brain import anystyle_integration as anystyle
from brain import boavizta_integration as boavizta

BIB = """1. Smith, J., & Jones, K. (2020). A study of things. Journal of Stuff, 12(3), 45-67. https://doi.org/10.1234/abc
2. Doe, A. (2018). Title here. In Proceedings of X (pp. 1-10).
3. Khan, S. (2021). Another paper title. Nature, 500(10), 100-110.
"""


class AnyStyleTests(unittest.TestCase):
    def test_reference_with_doi(self) -> None:
        out = anystyle.parse_reference(
            "Smith, J., & Jones, K. (2020). A study of things. "
            "Journal of Stuff, 12(3), 45-67. https://doi.org/10.1234/abc")
        self.assertTrue(out["ok"], out)
        ref = out["reference"]
        self.assertEqual(ref["year"], "2020")
        self.assertEqual(ref["authors"], ["Smith, J.", "Jones, K."])
        self.assertEqual(ref["title"], "A study of things")
        self.assertEqual(ref["venue"], "Journal of Stuff")
        self.assertEqual(ref["volume"], "12")
        self.assertEqual(ref["issue"], "3")
        self.assertEqual(ref["pages"], "45-67")
        self.assertEqual(ref["doi"], "10.1234/abc")
        self.assertGreater(out["confidence"], 0.8)

    def test_reference_pages(self) -> None:
        out = anystyle.parse_reference(
            "Doe, A. (2018). Title here. In Proceedings of X (pp. 1-10).")
        self.assertTrue(out["ok"], out)
        ref = out["reference"]
        self.assertEqual(ref["year"], "2018")
        self.assertIn("Title here", ref["title"])
        self.assertEqual(ref["pages"], "1-10")

    def test_parse_many(self) -> None:
        out = anystyle.parse_many(BIB)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["count"], 3)
        years = [r["reference"]["year"] for r in out["references"]]
        self.assertEqual(years, ["2020", "2018", "2021"])

    def test_errors(self) -> None:
        self.assertFalse(anystyle.parse_reference("")["ok"])
        self.assertFalse(anystyle.parse_reference(None)["ok"])
        self.assertFalse(anystyle.parse_many("")["ok"])


class BoaviztaTests(unittest.TestCase):
    def test_estimate(self) -> None:
        out = boavizta.estimate_impact(100, 500, pue=1.2, intensity_g_per_kwh=400,
                                       embodied_kg=1000)
        self.assertTrue(out["ok"], out)
        self.assertAlmostEqual(out["energy_kwh"], 60.0, places=4)
        self.assertAlmostEqual(out["use_kg_co2e"], 24.0, places=4)
        self.assertAlmostEqual(out["total_kg_co2e"], 1024.0, places=4)

    def test_estimate_validation(self) -> None:
        self.assertFalse(boavizta.estimate_impact(-1, 500)["ok"])
        self.assertFalse(boavizta.estimate_impact(10, 500, pue=9)["ok"])
        self.assertFalse(boavizta.estimate_impact("x", 500)["ok"])

    def test_server_payload(self) -> None:
        out = boavizta.server_payload("srv1", 16, 64, 1024)
        self.assertTrue(out["ok"], out)
        cfg = out["payload"]["configuration"]
        self.assertEqual(cfg["cpu"]["core_units"], 16)
        self.assertEqual(cfg["ram"]["capacity"], 64)
        self.assertEqual(cfg["disk"][0]["capacity"], 1024)
        self.assertFalse(boavizta.server_payload("")["ok"])

    def test_cloud_payload(self) -> None:
        out = boavizta.cloud_payload("aws", "m5.large", "us-east-1", 24)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["payload"]["provider"], "aws")
        self.assertEqual(out["payload"]["usage"]["hours_use_time"], 24.0)
        self.assertEqual(out["payload"]["usage"]["region"], "us-east-1")
        self.assertFalse(boavizta.cloud_payload("oracle", "x")["ok"])
        self.assertFalse(boavizta.cloud_payload("aws", "x", usage_hours=0)["ok"])


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertIn("NOASSERTION", anystyle.info()["license"])
        self.assertEqual(boavizta.info()["license"], "AGPL-3.0")


if __name__ == "__main__":
    unittest.main()
