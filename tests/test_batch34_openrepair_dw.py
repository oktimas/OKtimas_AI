"""Offline tests — batch 34 (OpenRepair Data #337, Datawrapper #449)."""
from __future__ import annotations

import json
import unittest

from brain import datawrapper_integration as dw
from brain import openrepair_integration as openrepair

REPAIRS = """id,category,product,repair_status,event_date,country
1,Electronic,Phone,fixed,2024-01-01,Pakistan
2,Electronic,Laptop,repairable,2024-01-02,Pakistan
3,Appliance,Mixer,end of life,2024-01-03,India
4,Furniture,Chair,unknown,2024-01-04,India
5,Electronic,Tablet,fixed,2024-01-05,Pakistan
"""

COLUMNS_DS = {"columns": {"x": ["a", "b", "c"], "y": ["1", "2.5", "3"]}}
ROWS_DS = [{"x": 1, "y": 2}, {"x": 2, "y": 3}]
CSV_DS = "x,y\n1,2\n3,4\n"


class OpenRepairTests(unittest.TestCase):
    def test_parse_events(self) -> None:
        out = openrepair.parse_events(REPAIRS)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["events"], 5)
        self.assertEqual(out["fixed"], 2)
        self.assertEqual(out["repairable"], 1)
        self.assertEqual(out["end_of_life"], 1)
        self.assertEqual(out["unknown"], 1)
        self.assertAlmostEqual(out["repair_rate"], 0.6, places=3)
        top = out["by_category"][0]
        self.assertEqual(top["category"], "Electronic")
        self.assertEqual(top["total"], 3)
        self.assertEqual(top["fixed"], 2)
        self.assertAlmostEqual(top["repair_ready_rate"], 1.0, places=3)
        self.assertEqual(out["sample"][0]["product"], "Phone")

    def test_errors(self) -> None:
        self.assertFalse(openrepair.parse_events(None)["ok"])
        self.assertFalse(openrepair.parse_events("a,b\n1,2\n")["ok"])


class DatawrapperTests(unittest.TestCase):
    def test_columns_json(self) -> None:
        out = dw.parse_dataset(json.dumps(COLUMNS_DS))
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["rows"], 3)
        self.assertEqual(out["columns"], ["x", "y"])
        self.assertEqual(out["rows"] if "rows" in out and isinstance(out["rows"], int) else 3, 3)
        self.assertEqual(out["stats"]["y"]["type"], "number")
        self.assertEqual(out["stats"]["y"]["min"], 1)
        self.assertEqual(out["stats"]["y"]["max"], 3)
        self.assertEqual(out["stats"]["x"]["type"], "text")
        self.assertFalse(out["length_mismatch"])
        self.assertEqual(out["sample"][1]["y"], 2.5)

    def test_rows_list(self) -> None:
        out = dw.parse_dataset(ROWS_DS)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["rows"], 2)
        self.assertEqual(out["stats"]["x"]["max"], 2)

    def test_csv_input(self) -> None:
        out = dw.parse_dataset(CSV_DS)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["rows"], 2)
        self.assertEqual(out["columns"], ["x", "y"])
        csv_out = dw.to_csv(CSV_DS)
        self.assertTrue(csv_out["ok"], csv_out)
        self.assertIn("x,y", csv_out["csv"])
        self.assertIn("1,2", csv_out["csv"])

    def test_to_csv_from_columns(self) -> None:
        out = dw.to_csv(json.dumps(COLUMNS_DS))
        self.assertTrue(out["ok"], out)
        lines = out["csv"].strip().split("\n")
        self.assertEqual(lines[0], "x,y")
        self.assertEqual(lines[1], "a,1")
        self.assertEqual(out["rows"], 3)

    def test_errors(self) -> None:
        self.assertFalse(dw.parse_dataset(42)["ok"])
        self.assertFalse(dw.parse_dataset({"x": 1})["ok"])


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertIn("none declared", openrepair.info()["license"])
        self.assertIn("none declared", dw.info()["license"])


if __name__ == "__main__":
    unittest.main()
