"""Offline tests — batch 29 (MetPy #343)."""
from __future__ import annotations

import unittest

from brain import metpy_integration as met


class MetpyTests(unittest.TestCase):
    def test_dewpoint(self) -> None:
        out = met.dewpoint(25, 60)
        self.assertTrue(out["ok"], out)
        self.assertAlmostEqual(out["dewpoint_c"], 16.68, places=1)
        self.assertIn("metpy", out["engine"])

    def test_wind_chill(self) -> None:
        out = met.wind_chill(0, 30)
        self.assertTrue(out["ok"], out)
        self.assertAlmostEqual(out["windchill_c"], -6.47, places=1)

    def test_heat_index(self) -> None:
        out = met.heat_index(32, 70)
        self.assertTrue(out["ok"], out)
        self.assertAlmostEqual(out["heat_index_c"], 40.41, places=1)

    def test_summary(self) -> None:
        out = met.humidity_summary(25, 60, 10)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["comfort"], "mild")
        self.assertAlmostEqual(out["dewpoint_c"], 16.68, places=1)
        hot = met.humidity_summary(32, 70, 5)
        self.assertEqual(hot["comfort"], "hot")
        self.assertIsNotNone(hot["heat_index_c"])

    def test_validation(self) -> None:
        self.assertFalse(met.dewpoint("x", 60)["ok"])
        self.assertFalse(met.dewpoint(25, 200)["ok"])
        self.assertFalse(met.wind_chill(25, 30)["ok"])   # too warm for wind chill
        self.assertFalse(met.heat_index(10, 70)["ok"])   # too cold for heat index


class MetadataTests(unittest.TestCase):
    def test_license(self) -> None:
        info = met.info()
        self.assertEqual(info["license"], "BSD-3-Clause")
        self.assertTrue(info["available"])
        self.assertEqual(info["pinned_version"], "1.7.1")


if __name__ == "__main__":
    unittest.main()
