"""Offline tests — BrainFlow (repo #63): real synthetic-board capture."""
from __future__ import annotations

import unittest

from brain import brainflow_integration as bf


class MetadataTests(unittest.TestCase):
    def test_info_mit_with_simpleble_note(self) -> None:
        info = bf.info()
        self.assertEqual(info["number"], 63)
        self.assertEqual(info["repo"], "https://github.com/brainflow-dev/brainflow")
        self.assertIn("MIT", info["license"])
        self.assertIn("SimpleBLE", info["license"])
        self.assertTrue(info["available"])
        self.assertIn("brainflow_capture", info["native_tools"])


class BoardTests(unittest.TestCase):
    def test_describe_synthetic(self) -> None:
        out = bf.describe_board("synthetic")
        self.assertTrue(out["ok"], out)
        self.assertGreater(out["sampling_rate"], 0)
        self.assertGreater(out["eeg_channel_count"], 0)

    def test_unknown_board(self) -> None:
        out = bf.describe_board("not-a-board")
        self.assertFalse(out["ok"])
        self.assertIn("unknown board", out["error"])


class CaptureTests(unittest.TestCase):
    def test_real_capture(self) -> None:
        out = bf.synthetic_capture(0.5)
        self.assertTrue(out["ok"], out)
        self.assertGreaterEqual(out["samples"], 1)
        self.assertGreaterEqual(out["channels"], 1)
        self.assertEqual(out["seconds"], 0.5)
        self.assertIn("first_channel_mean", out)

    def test_duration_validation(self) -> None:
        self.assertFalse(bf.synthetic_capture(0.0)["ok"])
        self.assertFalse(bf.synthetic_capture(9.0)["ok"])
        self.assertFalse(bf.synthetic_capture("abc")["ok"])


class ToolTests(unittest.TestCase):
    def test_tools(self) -> None:
        self.assertTrue(bf.tool_board()["ok"])
        self.assertTrue(bf.tool_capture(0.2)["ok"])
        self.assertEqual(bf.tool_info()["name"], "BrainFlow")


if __name__ == "__main__":
    unittest.main()
