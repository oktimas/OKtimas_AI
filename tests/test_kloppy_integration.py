"""Offline tests — kloppy (repo #54) integration."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from brain import kloppy_integration as kl


class FakeFrame:
    def __init__(self, rows):
        self._rows = rows

    def to_dict(self, orient="records"):
        assert orient == "records"
        return [dict(r) for r in self._rows]


class FakeDataset:
    def __init__(self, records=None):
        self._records = records or []
        self.metadata = type("M", (), {
            "dataset_type": "event", "frame_rate": None,
            "orientation": "STATIC_HOME_AWAY", "provider": "statsbomb",
            "pitch_dimensions": type("P", (), {"pitch_length": 105.0, "pitch_width": 68.0})(),
        })()

    def __iter__(self):
        return iter(self._records)

    def to_df(self):
        return FakeFrame([{"type": "PASS", "timestamp": "00:00:01"}])


class MetadataTests(unittest.TestCase):
    def test_info_bsd(self) -> None:
        info = kl.info()
        self.assertEqual(info["number"], 54)
        self.assertEqual(info["repo"], "https://github.com/PySport/kloppy")
        self.assertEqual(info["license"], "BSD-3-Clause")
        self.assertTrue(info["available"])
        self.assertIn("statsbomb", info["providers"])
        self.assertIn("kloppy_open", info["native_tools"])


class SummaryTests(unittest.TestCase):
    def test_summary(self) -> None:
        out = kl.dataset_summary(FakeDataset([1, 2, 3]))
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["records"], 3)
        self.assertEqual(out["dataset_type"], "event")
        self.assertEqual(out["pitch_length"], 105.0)

    def test_summary_bad_input(self) -> None:
        self.assertFalse(kl.dataset_summary(None)["ok"])


class RecordsTests(unittest.TestCase):
    def test_records_from_to_df(self) -> None:
        out = kl.to_records(FakeDataset())
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["rows"][0]["type"], "PASS")

    def test_records_from_iteration(self) -> None:
        out = kl.to_records(FakeDataset([{"a": 1}]))
        self.assertTrue(out["ok"])
        self.assertEqual(out["count"], 1)

    def test_records_bad_input(self) -> None:
        self.assertFalse(kl.to_records(None)["ok"])


class ProviderTests(unittest.TestCase):
    def test_invalid_provider(self) -> None:
        self.assertFalse(kl.load_open_data("nope", allow_network=True)["ok"])

    def test_open_data_requires_network(self) -> None:
        out = kl.load_open_data("statsbomb", "123")
        self.assertFalse(out["ok"])
        self.assertIn("allow_network=True", out["error"])

    def test_local_requires_flag_and_file(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            missing = str(Path(td) / "nope.json")
            self.assertFalse(kl.load_local("statsbomb", missing)["ok"])
            good = Path(td) / "match.json"
            good.write_text("{}", encoding="utf-8")
            out = kl.load_local("statsbomb", str(good))
            self.assertFalse(out["ok"])
            self.assertIn("allow_local=True", out["error"])


class ToolTests(unittest.TestCase):
    def test_tools(self) -> None:
        self.assertTrue(kl.tool_summary(FakeDataset())["ok"])
        self.assertTrue(kl.tool_records(FakeDataset())["ok"])
        self.assertFalse(kl.tool_open("statsbomb")["ok"])
        self.assertEqual(kl.tool_info()["name"], "kloppy")


if __name__ == "__main__":
    unittest.main()
