"""Offline tests — sdmx1 (repo #19) integration."""
from __future__ import annotations

import unittest

from brain import sdmx_integration as sd


class FakeFrame:
    def __init__(self, rows):
        self._rows = rows

    def reset_index(self):
        return self

    def to_dict(self, orient="records"):
        assert orient == "records"
        return [dict(r) for r in self._rows]


class MetadataTests(unittest.TestCase):
    def test_info_apache(self) -> None:
        info = sd.info()
        self.assertEqual(info["number"], 19)
        self.assertEqual(info["repo"], "https://github.com/khaeru/sdmx")
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertTrue(info["available"])
        self.assertIn("sdmx_fetch", info["native_tools"])


class UrlTests(unittest.TestCase):
    def test_build_default(self) -> None:
        out = sd.build_query_url("WB", "WDI")
        self.assertTrue(out["ok"], out)
        self.assertEqual(
            out["url"],
            "https://sdmx.org/api/v1/data/WB,WDI,latest/all")

    def test_build_with_key_and_params(self) -> None:
        out = sd.build_query_url("ECB", "EXR", key="USD+GBP", version="1.0",
                                 startPeriod="2020-01")
        self.assertTrue(out["ok"])
        self.assertIn("/data/ECB,EXR,1.0/USD+GBP", out["url"])
        self.assertIn("startPeriod=2020-01", out["url"])

    def test_invalid_inputs(self) -> None:
        self.assertFalse(sd.build_query_url("", "WDI")["ok"])
        self.assertFalse(sd.build_query_url("WB", "bad flow")["ok"])
        self.assertFalse(sd.build_query_url("WB", "WDI", base="ftp://x")["ok"])
        self.assertFalse(sd.build_query_url("WB", "WDI", key="<script>")["ok"])

    def test_parse_url(self) -> None:
        url = "https://sdmx.org/api/v1/data/WB,WDI,latest/all?startPeriod=2020"
        out = sd.parse_url(url)
        self.assertTrue(out["ok"])
        self.assertEqual(out["agency"], "WB")
        self.assertEqual(out["dataflow"], "WDI")
        self.assertEqual(out["key"], "all")
        self.assertEqual(out["params"]["startPeriod"], "2020")

    def test_parse_bad_url(self) -> None:
        self.assertFalse(sd.parse_url("not a url")["ok"])
        self.assertFalse(sd.parse_url("https://x.example/nothing")["ok"])


class RecordsTests(unittest.TestCase):
    def test_dataframe_like(self) -> None:
        out = sd.to_records(FakeFrame([{"FREQ": "A", "value": "1.5"}]))
        self.assertTrue(out["ok"])
        self.assertEqual(out["records"][0]["FREQ"], "A")
        self.assertEqual(out["records"][0]["value"], 1.5)

    def test_dict_and_list(self) -> None:
        self.assertEqual(sd.to_records({"A": 1})["records"][0]["key"], "A")
        self.assertEqual(sd.to_records([{"a": 1}, "bad"])["count"], 1)

    def test_bad_inputs(self) -> None:
        self.assertFalse(sd.to_records(None)["ok"])
        self.assertFalse(sd.to_records(42)["ok"])


class NetworkGateTests(unittest.TestCase):
    def test_fetch_requires_optin(self) -> None:
        out = sd.fetch("WB", "WDI")
        self.assertFalse(out["ok"])
        self.assertIn("allow_network=True", out["error"])

    def test_fetch_validates_before_network(self) -> None:
        self.assertFalse(sd.fetch("WB", "bad flow")["ok"])


class ToolTests(unittest.TestCase):
    def test_tools(self) -> None:
        self.assertTrue(sd.tool_url("WB", "WDI")["ok"])
        self.assertTrue(sd.tool_parse_url("https://x/data/WB,WDI,latest/all")["ok"])
        self.assertFalse(sd.tool_fetch("WB", "WDI")["ok"])
        self.assertEqual(sd.tool_info()["name"], "sdmx1")


if __name__ == "__main__":
    unittest.main()
