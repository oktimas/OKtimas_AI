"""Offline tests — batch 26 (SUMMA #309, FDS #313)."""
from __future__ import annotations

import unittest

from brain import fds_integration as fds
from brain import summa_integration as summa

FILEMANAGER = """! SUMMA fileManager for a test catchment
settingsPath            = settings/settings.txt
forcingPath             = forcing/
parameterPath           = parameters/
outputPath              = output/
simulStart              = 2002-01-01 00:00
simulFinsh              = 2002-12-31 23:00
"""

FDS_INPUT = """&HEAD CHID='test', TITLE='demo case' /
&TIME T_END=600. /
&MESH IJK=24,24,12, XB=-1.0,1.0,-1.0,1.0,0.0,1.0 /
&SURF ID='burner', HRRPUA=1000. /
&TAIL /
"""


class SummaTests(unittest.TestCase):
    def test_parse(self) -> None:
        out = summa.parse_filemanager(FILEMANAGER)
        self.assertTrue(out["ok"], out)
        settings = out["settings"]
        self.assertEqual(settings["settingsPath"], "settings/settings.txt")
        self.assertEqual(settings["outputPath"], "output/")
        self.assertEqual(out["missing_required"], [])
        self.assertEqual(out["comments"], 1)

    def test_missing(self) -> None:
        out = summa.parse_filemanager("settingsPath = x\n")
        self.assertEqual(sorted(out["missing_required"]),
                         ["forcingPath", "outputPath", "parameterPath"])

    def test_errors(self) -> None:
        self.assertFalse(summa.parse_filemanager(42)["ok"])


class FdsTests(unittest.TestCase):
    def test_parse(self) -> None:
        out = fds.parse_input(FDS_INPUT)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["count"], 5)
        self.assertEqual(out["known_records"], 5)
        self.assertEqual(out["t_end"], 600.0)
        self.assertEqual(len(out["meshes"]), 1)
        head = out["records"][0]["params"]
        self.assertEqual(head["CHID"], "test")
        self.assertEqual(head["TITLE"], "demo case")
        time_params = out["records"][1]["params"]
        self.assertEqual(time_params["T_END"], 600.0)
        surf = out["records"][3]["params"]
        self.assertEqual(surf["HRRPUA"], 1000)
        self.assertEqual(out["by_name"]["MESH"], 1)

    def test_mesh_arrays(self) -> None:
        out = fds.parse_input("&MESH IJK=10,20,30, XB=0.0,1.0 /")
        params = out["records"][0]["params"]
        self.assertEqual(params["IJK"], [10, 20, 30])
        self.assertEqual(params["XB"], [0.0, 1.0])

    def test_errors(self) -> None:
        self.assertFalse(fds.parse_input("no records here")["ok"])
        self.assertFalse(fds.parse_input(None)["ok"])


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertEqual(summa.info()["license"], "GPL-3.0")
        self.assertIn("NOASSERTION", fds.info()["license"])
        self.assertTrue(summa.info()["available"])


if __name__ == "__main__":
    unittest.main()
