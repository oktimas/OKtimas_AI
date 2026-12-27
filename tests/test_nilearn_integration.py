"""Offline tests — Nilearn (repo #62): real masking on synthetic fMRI."""
from __future__ import annotations

import unittest

from brain import nilearn_integration as nl

SHAPE = (5, 4, 4, 3)


def volume(value: float = 1.0):
    return [[[[value for _ in range(SHAPE[3])] for _ in range(SHAPE[2])]
             for _ in range(SHAPE[1])] for _ in range(SHAPE[0])]


class MetadataTests(unittest.TestCase):
    def test_info_bsd(self) -> None:
        info = nl.info()
        self.assertEqual(info["number"], 62)
        self.assertEqual(info["repo"], "https://github.com/nilearn/nilearn")
        self.assertEqual(info["license"], "BSD-3-Clause")
        self.assertTrue(info["available"])
        self.assertIn("nilearn_mask", info["native_tools"])


class DescribeTests(unittest.TestCase):
    def test_describe(self) -> None:
        out = nl.describe_image(volume(2.0))
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["shape"], list(SHAPE))
        self.assertEqual(out["voxels"], 80)
        self.assertEqual(out["timepoints"], 3)
        self.assertAlmostEqual(out["mean"], 2.0, places=5)

    def test_validation(self) -> None:
        self.assertFalse(nl.describe_image([[[1, 2], [3, 4]]])["ok"])
        self.assertFalse(nl.describe_image([[["a"]]])["ok"])


class MaskTests(unittest.TestCase):
    def test_mask_explicit(self) -> None:
        mask = [[[1 for _ in range(SHAPE[2])] for _ in range(SHAPE[1])] for _ in range(SHAPE[0])]
        out = nl.mask_signals(volume(1.0), mask)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["timepoints"], 3)
        self.assertEqual(out["voxels"], 80)
        self.assertAlmostEqual(out["mean_signal"], 1.0, places=5)
        self.assertEqual(out["first_timepoint_preview"][0], 1.0)

    def test_mask_shape_mismatch(self) -> None:
        out = nl.mask_signals(volume(1.0), [[[1, 0], [1, 0]]])
        self.assertFalse(out["ok"])
        self.assertIn("mask shape", out["error"])

    def test_mask_not_3d(self) -> None:
        self.assertFalse(nl.mask_signals(volume(1.0), [1, 2, 3])["ok"])


class ToolTests(unittest.TestCase):
    def test_tools(self) -> None:
        self.assertTrue(nl.tool_describe(volume(0.5))["ok"])
        self.assertTrue(nl.tool_mask(volume(0.5))["ok"])
        self.assertEqual(nl.tool_info()["name"], "Nilearn")


if __name__ == "__main__":
    unittest.main()
