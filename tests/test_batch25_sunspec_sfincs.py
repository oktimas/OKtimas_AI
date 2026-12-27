"""Offline tests — batch 25 (SunSpec models #305, SFINCS #319)."""
from __future__ import annotations

import json
import unittest

from brain import sfincs_integration as sfincs
from brain import sunspec_integration as sunspec

MODEL = {
    "group": 160, "name": "MPPT",
    "points": [
        {"name": "ID", "type": "uint16", "offset": 0, "mandatory": "M"},
        {"name": "DCA", "type": "uint16", "offset": 1, "units": "A", "mandatory": "M"},
        {"name": "DCV", "type": "uint16", "offset": 2, "units": "V", "mandatory": "M"},
        {"name": "TMP", "type": "int16", "offset": 3, "units": "C", "mandatory": "O"},
    ],
}

SFINCS_INPUT = """! SFINCS test
mmax = 1000
nmax = 1200
dx = 60.0
dy = 60.0
x0 = 0.0
y0 = 0.0
dn = 0.05
cdn = 0.001
[boundary]
bndfile = bnd.bnd
[structure]
snapwave = 0
"""


class SunSpecTests(unittest.TestCase):
    def test_parse(self) -> None:
        out = sunspec.parse_model(json.dumps(MODEL))
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["model_id"], 160)
        self.assertEqual(out["name"], "MPPT")
        self.assertEqual(out["point_count"], 4)
        self.assertEqual(out["point_span"], 4)

    def test_find_point(self) -> None:
        model = sunspec.parse_model(MODEL)
        out = sunspec.find_point(model, "dcv")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["point"]["offset"], 2)
        self.assertEqual(out["point"]["units"], "V")
        self.assertFalse(sunspec.find_point(model, "NOPE")["ok"])

    def test_errors(self) -> None:
        self.assertFalse(sunspec.parse_model("not json")["ok"])
        self.assertFalse(sunspec.parse_model({"name": "x"})["ok"])
        self.assertFalse(sunspec.find_point("nope", "ID")["ok"])


class SfincsTests(unittest.TestCase):
    def test_parse(self) -> None:
        out = sfincs.parse_input(SFINCS_INPUT)
        self.assertTrue(out["ok"], out)
        params = out["parameters"]
        self.assertEqual(params["mmax"], 1000.0)
        self.assertEqual(params["dx"], 60.0)
        self.assertEqual(params["bndfile"], "bnd.bnd")
        self.assertEqual(out["missing_required"], [])
        self.assertIn("snapwave", out["sections"]["structure"])

    def test_missing_required(self) -> None:
        out = sfincs.parse_input("mmax = 10\ndn = 0.1\n")
        self.assertEqual(out["missing_required"], ["cdn"])
        self.assertIn("mmax", out["parameters"])

    def test_comments_and_warnings(self) -> None:
        out = sfincs.parse_input("! comment\n[grid]\nrw = 0.01\nnot a parameter\n")
        self.assertTrue(out["ok"])
        self.assertTrue(any("unparsed" in w for w in out["warnings"]))
        self.assertEqual(out["sections"]["grid"], ["rw"])

    def test_errors(self) -> None:
        self.assertFalse(sfincs.parse_input(None)["ok"])


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertEqual(sunspec.info()["license"], "Apache-2.0")
        self.assertEqual(sfincs.info()["license"], "GPL-3.0")
        self.assertTrue(sunspec.info()["available"])


if __name__ == "__main__":
    unittest.main()
