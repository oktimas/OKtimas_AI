"""Offline tests — FastF1 (repo #55) integration."""
from __future__ import annotations

import unittest

from brain import fastf1_integration as f1


class FakeLaps:
    def __len__(self):
        return 57


class FakeEvent:
    EventName = "Bahrain Grand Prix"
    year = 2024


class FakeSession:
    name = "Race"
    event = FakeEvent()
    laps = FakeLaps()
    drivers = {"VER": 1, "HAM": 2}

    def __init__(self):
        self.load_calls = []

    def load(self, **kwargs):
        self.load_calls.append(kwargs)
        return self


class MetadataTests(unittest.TestCase):
    def test_info_mit(self) -> None:
        info = f1.info()
        self.assertEqual(info["number"], 55)
        self.assertEqual(info["repo"], "https://github.com/theOehrly/Fast-F1")
        self.assertEqual(info["license"], "MIT")
        self.assertTrue(info["available"])
        self.assertIn("R", info["session_ids"])
        self.assertIn("f1_session", info["native_tools"])


class LapTimeTests(unittest.TestCase):
    def test_format(self) -> None:
        self.assertEqual(f1.format_laptime(83.456)["lap_time"], "1:23.456")
        self.assertEqual(f1.format_laptime(5.5)["lap_time"], "5.500")
        self.assertFalse(f1.format_laptime("abc")["ok"])
        self.assertFalse(f1.format_laptime(-1)["ok"])

    def test_parse(self) -> None:
        out = f1.parse_laptime("1:23.456")
        self.assertTrue(out["ok"])
        self.assertAlmostEqual(out["seconds"], 83.456, places=3)
        self.assertAlmostEqual(f1.parse_laptime("83.456")["seconds"], 83.456, places=3)
        self.assertFalse(f1.parse_laptime("1:2:3")["ok"])
        self.assertFalse(f1.parse_laptime("")["ok"])

    def test_roundtrip(self) -> None:
        formatted = f1.format_laptime(95.1234)["lap_time"]
        self.assertAlmostEqual(f1.parse_laptime(formatted)["seconds"], 95.123, places=3)


class SessionSummaryTests(unittest.TestCase):
    def test_summary(self) -> None:
        out = f1.session_summary(FakeSession())
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["event"], "Bahrain Grand Prix")
        self.assertEqual(out["session"], "Race")
        self.assertEqual(out["laps"], 57)
        self.assertEqual(out["drivers"], 2)

    def test_bad_input(self) -> None:
        self.assertFalse(f1.session_summary(None)["ok"])


class NetworkGateTests(unittest.TestCase):
    def test_gate(self) -> None:
        out = f1.load_session(2024, "Bahrain")
        self.assertFalse(out["ok"])
        self.assertIn("allow_network=True", out["error"])

    def test_validation(self) -> None:
        self.assertFalse(f1.load_session("abc", "Bahrain", allow_network=True)["ok"])
        self.assertFalse(f1.load_session(2024, "", allow_network=True)["ok"])
        self.assertFalse(f1.load_session(2024, "Bahrain", "XYZ", allow_network=True)["ok"])
        self.assertFalse(f1.load_session(1200, "Bahrain", allow_network=True)["ok"])

    def test_with_injected_loader(self) -> None:
        session = FakeSession()
        out = f1.load_session(2024, "Bahrain", "R", allow_network=True,
                              loader=lambda y, g, i: session)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["laps"], 57)
        self.assertEqual(session.load_calls, [{"telemetry": False, "weather": False, "messages": False}])

    def test_loader_failure(self) -> None:
        def boom(*a):
            raise RuntimeError("rate limited")

        out = f1.load_session(2024, "Bahrain", allow_network=True, loader=boom)
        self.assertFalse(out["ok"])
        self.assertIn("rate limited", out["error"])


class ToolTests(unittest.TestCase):
    def test_tools(self) -> None:
        self.assertTrue(f1.tool_laptime(90)["ok"])
        self.assertTrue(f1.tool_parse_laptime("1:30.000")["ok"])
        self.assertFalse(f1.tool_session(2024, "Bahrain")["ok"])
        self.assertEqual(f1.tool_info()["name"], "FastF1")


if __name__ == "__main__":
    unittest.main()
