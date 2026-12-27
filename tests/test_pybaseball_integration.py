"""Offline tests — pybaseball (repo #52) integration."""
from __future__ import annotations

import unittest

from brain import pybaseball_integration as pb


class FakeFrame:
    def __init__(self, rows):
        self._rows = rows

    def to_dict(self, orient="records"):
        assert orient == "records"
        return [dict(r) for r in self._rows]


class MetadataTests(unittest.TestCase):
    def test_info_mit(self) -> None:
        info = pb.info()
        self.assertEqual(info["number"], 52)
        self.assertEqual(info["repo"], "https://github.com/jldbc/pybaseball")
        self.assertEqual(info["license"], "MIT")
        self.assertTrue(info["available"])
        self.assertIn("baseball_line", info["native_tools"])


class BattingLineTests(unittest.TestCase):
    def test_known_line(self) -> None:
        # 500 AB, 150 H, 30 2B, 2 3B, 20 HR, 50 BB, 5 HBP, 3 SF
        out = pb.batting_line({"AB": 500, "H": 150, "2B": 30, "3B": 2, "HR": 20,
                               "BB": 50, "HBP": 5, "SF": 3})
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["avg"], 0.3)
        self.assertEqual(out["total_bases"], 150 - 52 + 60 + 6 + 80)  # 244
        self.assertAlmostEqual(out["slg"], 0.488, places=3)
        # OBP = (150+50+5)/(500+50+5+3) = 205/558 = 0.367
        self.assertAlmostEqual(out["obp"], 0.367, places=3)
        self.assertAlmostEqual(out["ops"], round(out["obp"] + out["slg"], 3), places=3)

    def test_zero_ab_rejected(self) -> None:
        self.assertFalse(pb.batting_line({"AB": 0, "H": 0})["ok"])
        self.assertFalse(pb.batting_line("nope")["ok"])

    def test_hits_cannot_exceed_ab(self) -> None:
        self.assertFalse(pb.batting_line({"AB": 10, "H": 11})["ok"])

    def test_alternate_keys(self) -> None:
        out = pb.batting_line({"at_bats": 100, "hits": 30, "home_runs": 5, "walks": 10})
        self.assertTrue(out["ok"])
        self.assertEqual(out["avg"], 0.3)


class RowTests(unittest.TestCase):
    def test_dataframe_like(self) -> None:
        out = pb.normalize_rows(FakeFrame([{"player": "A", "HR": 40}]))
        self.assertTrue(out["ok"])
        self.assertEqual(out["rows"][0]["HR"], 40)

    def test_dict_and_list(self) -> None:
        self.assertEqual(pb.normalize_rows({"a": 1})["count"], 1)
        self.assertEqual(pb.normalize_rows([{"a": 1}, "bad"])["count"], 1)

    def test_bad_inputs(self) -> None:
        self.assertFalse(pb.normalize_rows(None)["ok"])
        self.assertFalse(pb.normalize_rows(42)["ok"])


class NetworkGateTests(unittest.TestCase):
    def test_statcast_gate_and_dates(self) -> None:
        self.assertFalse(pb.statcast("2024-04-01", "2024-04-02")["ok"])
        self.assertFalse(pb.statcast("04/01/2024", "2024-04-02", allow_network=True)["ok"])
        self.assertFalse(pb.statcast("2024-05-01", "2024-04-01", allow_network=True)["ok"])

    def test_batting_gate_and_season(self) -> None:
        self.assertFalse(pb.season_batting(2024)["ok"])
        self.assertFalse(pb.season_batting("abc", allow_network=True)["ok"])
        self.assertFalse(pb.season_batting(1200, allow_network=True)["ok"])


class InjectedFetcherTests(unittest.TestCase):
    def test_statcast_with_fetcher(self) -> None:
        calls = []

        def fake(start, end):
            calls.append((start, end))
            return FakeFrame([{"pitch_type": "FF", "release_speed": 95.1}])

        out = pb.statcast("2024-04-01", "2024-04-02", allow_network=True, fetcher=fake)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["rows"][0]["pitch_type"], "FF")
        self.assertEqual(calls, [("2024-04-01", "2024-04-02")])

    def test_batting_with_fetcher(self) -> None:
        out = pb.season_batting(2024, allow_network=True,
                                fetcher=lambda year: [{"player": "Judge", "HR": 58}])
        self.assertTrue(out["ok"])
        self.assertEqual(out["rows"][0]["player"], "Judge")

    def test_fetcher_failure_structured(self) -> None:
        def boom(*a, **k):
            raise RuntimeError("blocked")

        out = pb.statcast("2024-04-01", "2024-04-02", allow_network=True, fetcher=boom)
        self.assertFalse(out["ok"])
        self.assertIn("blocked", out["error"])


class ToolTests(unittest.TestCase):
    def test_tools(self) -> None:
        self.assertTrue(pb.tool_line({"AB": 10, "H": 3})["ok"])
        self.assertFalse(pb.tool_statcast("2024-04-01", "2024-04-02")["ok"])
        self.assertFalse(pb.tool_batting(2024)["ok"])
        self.assertEqual(pb.tool_info()["name"], "pybaseball")


if __name__ == "__main__":
    unittest.main()
