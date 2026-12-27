"""Offline tests — batch 27 (VIC #310, PRMS #311)."""
from __future__ import annotations

import unittest

from brain import prms_integration as prms
from brain import vic_integration as vic

VIC_GLOBAL = """# VIC global parameter file
NLAYER      3
FORCING1    forcing_data/   # path
PARAMETERS  params/soil_params.txt
OUTFILE     results/out.txt
STARTYEAR   2000
ENDYEAR     2001
"""

PRMS_FILE = """** Dimensions
nhru 2
nsegment 1
** Parameters
hru_area 1.0 2.5
hru_elev 1200 1500
hru_frac_perv 0.25 0.40
"""


class VicTests(unittest.TestCase):
    def test_parse(self) -> None:
        out = vic.parse_global(VIC_GLOBAL)
        self.assertTrue(out["ok"], out)
        settings = out["settings"]
        self.assertEqual(settings["NLAYER"], "3")
        self.assertEqual(settings["FORCING1"], "forcing_data/")
        self.assertEqual(settings["OUTFILE"], "results/out.txt")
        self.assertEqual(out["missing_required"], [])
        self.assertGreaterEqual(out["comments"], 1)
        self.assertEqual(out["nlayer"], "3")

    def test_missing(self) -> None:
        out = vic.parse_global("NLAYER 2\n")
        self.assertEqual(sorted(out["missing_required"]),
                         ["FORCING1", "OUTFILE", "PARAMETERS"])

    def test_errors(self) -> None:
        self.assertFalse(vic.parse_global(42)["ok"])


class PrmsTests(unittest.TestCase):
    def test_parse(self) -> None:
        out = prms.parse_parameters(PRMS_FILE)
        self.assertTrue(out["ok"], out)
        params = out["parameters"]
        self.assertEqual(params["hru_area"], [1.0, 2.5])
        self.assertEqual(params["hru_elev"], [1200, 1500])
        self.assertEqual(out["dimensions"]["nhru"], 2)
        self.assertEqual(out["dimensions"]["nsegment"], 1)
        self.assertGreaterEqual(out["comments"], 2)

    def test_single_value(self) -> None:
        out = prms.parse_parameters("** dims\nnhru 5\ntmax 10.5\n")
        self.assertEqual(out["parameters"]["nhru"], 5)
        self.assertEqual(out["parameters"]["tmax"], 10.5)

    def test_errors(self) -> None:
        self.assertFalse(prms.parse_parameters(None)["ok"])


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertEqual(vic.info()["license"], "MIT")
        self.assertIn("none declared", prms.info()["license"])


if __name__ == "__main__":
    unittest.main()
