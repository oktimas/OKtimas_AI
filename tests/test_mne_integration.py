"""Offline tests — MNE-Python (repo #61): real EEG maths on synthetic data."""
from __future__ import annotations

import math
import unittest

from brain import mne_integration as mne_i

SFREQ = 250
SECONDS = 4


def sine(n_channels: int = 2, freq: float = 10.0) -> list:
    samples = SFREQ * SECONDS
    rows = []
    for ch in range(n_channels):
        rows.append([math.sin(2 * math.pi * freq * (i / SFREQ) + ch) for i in range(samples)])
    return rows


class MetadataTests(unittest.TestCase):
    def test_info_bsd(self) -> None:
        info = mne_i.info()
        self.assertEqual(info["number"], 61)
        self.assertEqual(info["repo"], "https://github.com/mne-tools/mne-python")
        self.assertEqual(info["license"], "BSD-3-Clause")
        self.assertTrue(info["available"])
        self.assertIn("mne_psd", info["native_tools"])


class RawTests(unittest.TestCase):
    def test_make_raw(self) -> None:
        out = mne_i.make_raw(sine(), SFREQ)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["channels"], 2)
        self.assertEqual(out["samples"], SFREQ * SECONDS)
        self.assertAlmostEqual(out["duration_s"], float(SECONDS), places=2)
        self.assertEqual(out["sfreq"], float(SFREQ))

    def test_one_dimensional(self) -> None:
        out = mne_i.make_raw([0.0] * 100, 100)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["channels"], 1)

    def test_validation(self) -> None:
        self.assertFalse(mne_i.make_raw(sine(), "abc")["ok"])
        self.assertFalse(mne_i.make_raw(sine(), 0)["ok"])
        self.assertFalse(mne_i.make_raw(sine(), SFREQ, channels=["only-one"])["ok"])
        self.assertFalse(mne_i.make_raw([[1, 2], [3, 4]], SFREQ, channels=["a", "b", "c"])["ok"])
        self.assertFalse(mne_i.make_raw("not data", SFREQ)["ok"])


class FilterTests(unittest.TestCase):
    def test_filter(self) -> None:
        built = mne_i.make_raw(sine(), SFREQ)
        out = mne_i.filter_raw(built["raw"], 1.0, 30.0)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["l_freq"], 1.0)
        self.assertEqual(out["h_freq"], 30.0)

    def test_filter_validation(self) -> None:
        built = mne_i.make_raw(sine(), SFREQ)
        self.assertFalse(mne_i.filter_raw(built["raw"], 30, 1)["ok"])
        self.assertFalse(mne_i.filter_raw(None)["ok"])


class PsdTests(unittest.TestCase):
    def test_peak_frequency(self) -> None:
        built = mne_i.make_raw(sine(freq=10.0), SFREQ)
        out = mne_i.psd_summary(built["raw"], 1, 45)
        self.assertTrue(out["ok"], out)
        self.assertEqual(len(out["channels"]), 2)
        for row in out["channels"]:
            self.assertAlmostEqual(row["peak_freq_hz"], 10.0, delta=1.5)
            self.assertGreater(row["peak_power"], 0)

    def test_psd_validation(self) -> None:
        built = mne_i.make_raw(sine(), SFREQ)
        self.assertFalse(mne_i.psd_summary(built["raw"], 20, 10)["ok"])


class ToolTests(unittest.TestCase):
    def test_tools(self) -> None:
        out = mne_i.tool_raw(sine(1), SFREQ)
        self.assertTrue(out["ok"])
        self.assertNotIn("raw", out)
        self.assertTrue(mne_i.tool_filter(sine(1), SFREQ)["ok"])
        self.assertTrue(mne_i.tool_psd(sine(1), SFREQ)["ok"])
        self.assertEqual(mne_i.tool_info()["name"], "MNE-Python")


if __name__ == "__main__":
    unittest.main()
