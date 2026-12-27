"""Offline tests — wbgapi (repo #18) integration."""
from __future__ import annotations

import unittest

from brain import wbgapi_integration as wbapi


class FakeFrame:
    """Minimal pandas-like frame: reset_index() -> to_dict(records)."""

    def __init__(self, rows):
        self._rows = rows

    def reset_index(self):
        return self

    @property
    def columns(self):
        return ["economy", "2019", "2020"]

    def to_dict(self, orient="records"):
        assert orient == "records"
        return [dict(r) for r in self._rows]


class MetadataTests(unittest.TestCase):
    def test_info_mit(self) -> None:
        info = wbapi.info()
        self.assertEqual(info["number"], 18)
        self.assertEqual(info["repo"], "https://github.com/tgherzog/wbgapi")
        self.assertEqual(info["license"], "MIT")
        self.assertTrue(info["available"])
        self.assertIn("wb_fetch", info["native_tools"])


class IndicatorTests(unittest.TestCase):
    def test_valid_and_invalid(self) -> None:
        self.assertEqual(wbapi.validate_indicator("sp.pop.totl")["code"], "SP.POP.TOTL")
        self.assertFalse(wbapi.validate_indicator("")["ok"])
        self.assertFalse(wbapi.validate_indicator("bad code with spaces")["ok"])
        self.assertFalse(wbapi.validate_indicator(None)["ok"])


class ParseTests(unittest.TestCase):
    def test_parse_dataframe(self) -> None:
        df = FakeFrame([
            {"economy": "Pakistan", "2019": 216565318.0, "2020": 220892331.0},
            {"economy": "India", "2019": 1366417754.0, "2020": None},
        ])
        out = wbapi.parse_dataframe(df)
        self.assertTrue(out["ok"])
        self.assertEqual(out["index"], "economy")
        self.assertEqual(out["count"], 3)  # None skipped honestly
        self.assertEqual(out["records"][0], {"economy": "Pakistan", "year": "2019", "value": 216565318.0})

    def test_parse_bad_input(self) -> None:
        self.assertFalse(wbapi.parse_dataframe(None)["ok"])
        self.assertFalse(wbapi.parse_dataframe("nope")["ok"])


class TableTests(unittest.TestCase):
    RECORDS = [{"economy": "Pakistan", "year": "2020", "value": 220892331.0}]

    def test_markdown(self) -> None:
        out = wbapi.format_table(self.RECORDS)
        self.assertTrue(out["ok"])
        self.assertIn("| Economy | Year | Value |", out["text"])
        self.assertIn("Pakistan", out["text"])

    def test_csv_and_json(self) -> None:
        self.assertIn("economy,year,value", wbapi.format_table(self.RECORDS, "csv")["text"])
        self.assertIn('"economy": "Pakistan"', wbapi.format_table(self.RECORDS, "json")["text"])

    def test_bad_records_skipped(self) -> None:
        out = wbapi.format_table([{"economy": "X", "year": "1", "value": 1}, "bad", 42])
        self.assertIn("X", out["text"])


class NetworkGateTests(unittest.TestCase):
    def test_fetch_requires_network(self) -> None:
        out = wbapi.fetch("SP.POP.TOTL")
        self.assertFalse(out["ok"])
        self.assertIn("allow_network=True", out["error"])

    def test_fetch_validates_indicator_first(self) -> None:
        self.assertFalse(wbapi.fetch("bad code")["ok"])

    def test_search_gate_and_short_query(self) -> None:
        self.assertFalse(wbapi.search("population")["ok"])
        self.assertIn("allow_network", wbapi.search("population")["error"])
        self.assertFalse(wbapi.search("x", allow_network=True)["ok"])


class ToolTests(unittest.TestCase):
    def test_tools(self) -> None:
        self.assertTrue(wbapi.tool_indicator("NY.GDP.MKTP.CD")["ok"])
        self.assertTrue(wbapi.tool_table([{"economy": "A", "year": "1", "value": 2}])["ok"])
        self.assertFalse(wbapi.tool_fetch("NY.GDP.MKTP.CD")["ok"])
        self.assertEqual(wbapi.tool_info()["name"], "wbgapi")


if __name__ == "__main__":
    unittest.main()
