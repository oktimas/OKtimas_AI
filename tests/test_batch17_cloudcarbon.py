"""Offline tests — batch 17 (Cloud Carbon Footprint #281)."""
from __future__ import annotations

import unittest

from brain import cloud_carbon_integration as ccf

RECORDS = [
    {"service": "EC2", "region": "us-east-1", "instance_hours": 10,
     "min_watts": 50, "max_watts": 150, "utilization": 0.5, "pue": 1.1,
     "intensity_g_per_kwh": 400},
    {"service": "EC2", "region": "eu-west-1", "instance_hours": 5,
     "min_watts": 50, "max_watts": 150, "utilization": 0.5, "pue": 1.2,
     "intensity_g_per_kwh": 250},
    {"service": "S3", "region": "us-east-1", "instance_hours": 2,
     "min_watts": 1, "max_watts": 2, "utilization": 0.1, "pue": 1.1,
     "intensity_g_per_kwh": 400},
]


class CcfTests(unittest.TestCase):
    def test_estimate_math(self) -> None:
        # avg 100 W * 10 h * 1.1 PUE = 1.1 kWh; * 400 g/kWh = 0.44 kg
        out = ccf.estimate(10, 50, 150, 0.5, 1.1, 400)
        self.assertTrue(out["ok"], out)
        self.assertAlmostEqual(out["avg_watts"], 100.0, places=3)
        self.assertAlmostEqual(out["energy_kwh"], 1.1, places=6)
        self.assertAlmostEqual(out["emissions_kg"], 0.44, places=6)

    def test_estimate_zero(self) -> None:
        out = ccf.estimate(0)
        self.assertTrue(out["ok"])
        self.assertEqual(out["energy_kwh"], 0.0)
        self.assertEqual(out["emissions_kg"], 0.0)

    def test_estimate_validation(self) -> None:
        self.assertFalse(ccf.estimate("x")["ok"])
        self.assertFalse(ccf.estimate(10, utilization=2)["ok"])
        self.assertFalse(ccf.estimate(10, pue=0.5)["ok"])
        self.assertFalse(ccf.estimate(10, min_watts=200, max_watts=100)["ok"])
        self.assertFalse(ccf.estimate(-1)["ok"])

    def test_summarize(self) -> None:
        out = ccf.summarize(RECORDS)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["records"], 3)
        self.assertAlmostEqual(out["instance_hours"], 17.0, places=3)
        self.assertGreater(out["total_emissions_kg"], 0)
        self.assertEqual(out["by_service"][0]["value"], "EC2")
        self.assertGreater(out["by_service"][0]["emissions_kg"],
                           out["by_service"][1]["emissions_kg"])
        self.assertEqual(out["by_region"][0]["value"], "us-east-1")
        self.assertAlmostEqual(out["emissions_tonnes"],
                               out["total_emissions_kg"] / 1000.0, places=6)

    def test_summarize_errors(self) -> None:
        self.assertFalse(ccf.summarize("nope")["ok"])


class MetadataTests(unittest.TestCase):
    def test_license(self) -> None:
        self.assertEqual(ccf.info()["license"], "Apache-2.0")
        self.assertTrue(ccf.info()["available"])


if __name__ == "__main__":
    unittest.main()
