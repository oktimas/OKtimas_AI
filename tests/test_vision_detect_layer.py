# -*- coding: utf-8 -*-
"""Tests for brain.vision_detect_layer — repos #29/#30/#31/#32."""
from __future__ import annotations

import json
import os
import shutil
import tempfile
import unittest

_TMP = tempfile.mkdtemp(prefix="vision_detect_test_")
os.environ["OKTIMAS_VISION_DETECT_DIR"] = _TMP

from brain import vision_detect_layer as vd  # noqa: E402

GRID = [
    [0.1, 0.1, 0.1, 0.1],
    [0.1, 0.9, 0.8, 0.1],
    [0.1, 0.8, 0.9, 0.1],
    [0.1, 0.1, 0.1, 0.1],
]
CORNERS = [
    [0.9, 0.0, 0.0, 0.9],
    [0.0, 0.0, 0.0, 0.0],
    [0.9, 0.0, 0.0, 0.9],
]
GLYPHS = [
    {"text": "Hello", "x": 0, "y": 0, "conf": 0.9},
    {"text": "world", "x": 10, "y": 1, "conf": 0.8},
    {"text": "سلاام", "x": 0, "y": 30, "conf": 0.7},
]


class VisionDetectTests(unittest.TestCase):
    def setUp(self):
        vd.clean("CLEAN ALL")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(_TMP, ignore_errors=True)

    def test_check(self):
        r = vd.tool_vision_detect("check")
        self.assertTrue(r["ok"])
        self.assertEqual(len(r["upstreams"]), 4)
        self.assertIn("AGPL", r["license"])

    def test_detect_one_component(self):
        r = vd.tool_vision_detect("detect", grid=GRID, threshold=0.5)
        self.assertTrue(r["ok"])
        self.assertEqual(r["components"], 1)
        self.assertEqual(r["count"], 1)
        self.assertEqual(r["boxes"][0]["bbox"] if "bbox" in r["boxes"][0]
                         else [r["boxes"][0]["x1"], r["boxes"][0]["y1"],
                               r["boxes"][0]["x2"], r["boxes"][0]["y2"]],
                         [1, 1, 2, 2])

    def test_detect_score_and_label(self):
        r = vd.detect(GRID, 0.5, labels="cat,dog")
        self.assertEqual(r["boxes"][0]["score"], 0.9)
        self.assertEqual(r["boxes"][0]["label"], "cat")

    def test_detect_four_components(self):
        r = vd.detect(CORNERS, 0.5)
        self.assertEqual(r["components"], 4)
        self.assertEqual(r["count"], 4)

    def test_detect_threshold_guard(self):
        r = vd.tool_vision_detect("detect", grid=GRID, threshold=2.0)
        self.assertFalse(r["ok"])

    def test_detect_bad_grid(self):
        r = vd.tool_vision_detect("detect", grid=[[0.1, 0.2], [0.3]])
        self.assertFalse(r["ok"])

    def test_detect_grid_too_big(self):
        r = vd.tool_vision_detect("detect", grid=[[0.1] * 201])
        self.assertFalse(r["ok"])

    def test_detect_json_string(self):
        r = vd.detect(json.dumps(GRID))
        self.assertEqual(r["components"], 1)

    def test_nms_suppresses_overlap(self):
        boxes = [
            {"x1": 0, "y1": 0, "x2": 4, "y2": 4, "score": 0.9},
            {"x1": 1, "y1": 1, "x2": 5, "y2": 5, "score": 0.7},
        ]
        kept = vd.nms(boxes, 0.4)
        self.assertEqual(len(kept), 1)
        self.assertEqual(kept[0]["score"], 0.9)

    def test_nms_iou_guard(self):
        with self.assertRaises(ValueError):
            vd.nms([], 2.0)

    def test_ocr_two_lines(self):
        r = vd.tool_vision_detect("ocr", model=GLYPHS)
        self.assertTrue(r["ok"])
        self.assertEqual(r["count"], 2)
        self.assertEqual(r["text"], "Hello world\nسلاام")

    def test_ocr_line_confidence(self):
        r = vd.ocr(GLYPHS)
        self.assertEqual(r["lines"][0]["confidence"], 0.85)
        self.assertEqual(r["confidence"], 0.8)

    def test_ocr_reading_order(self):
        shuffled = [GLYPHS[1], GLYPHS[0], GLYPHS[2]]
        r = vd.ocr(shuffled)
        self.assertEqual(r["lines"][0]["text"], "Hello world")

    def test_ocr_empty(self):
        r = vd.tool_vision_detect("ocr", model=[])
        self.assertFalse(r["ok"])

    def test_ocr_bad_confidence_clamped(self):
        r = vd.ocr([{"text": "x", "conf": 5.0}])
        self.assertEqual(r["confidence"], 1.0)

    def test_segment_full_region(self):
        grid = [[0.9] * 5 for _ in range(5)]
        r = vd.tool_vision_detect("segment", grid=grid, seeds=[[2, 2]])
        self.assertTrue(r["ok"])
        self.assertEqual(r["area"], 25)
        self.assertEqual(r["regions"][0]["bbox"], [0, 0, 4, 4])

    def test_segment_mask_and_rle(self):
        grid = [[0.9] * 3 for _ in range(3)]
        r = vd.segment(grid, [[1, 1]])
        self.assertEqual(len(r["mask"]), 3)
        self.assertEqual(r["rle"][0], [[0, 2, 1]])

    def test_segment_low_seed_rejected(self):
        grid = [[0.1] * 3 for _ in range(3)]
        r = vd.segment(grid, [[1, 1]], 0.5)
        self.assertFalse(r["regions"][0]["accepted"])
        self.assertEqual(r["area"], 0)

    def test_segment_seed_out_of_range(self):
        r = vd.tool_vision_detect("segment", grid=[[0.9]], seeds=[[9, 9]])
        self.assertFalse(r["ok"])

    def test_segment_bad_seed_shape(self):
        r = vd.tool_vision_detect("segment", grid=[[0.9]], seeds=[[1]])
        self.assertFalse(r["ok"])

    def test_segment_area_cap(self):
        grid = [[0.9] * 10 for _ in range(10)]
        r = vd.segment(grid, [[0, 0]], max_area=5)
        self.assertEqual(r["area"], 5)

    def test_batch_detect(self):
        r = vd.tool_vision_detect("batch", model=[GRID, CORNERS],
                                  batch_op="detect")
        self.assertTrue(r["ok"])
        self.assertEqual(r["count"], 2)
        self.assertTrue(all(x["ok"] for x in r["results"]))

    def test_batch_ocr(self):
        r = vd.batch([GLYPHS], "ocr")
        self.assertEqual(r["results"][0]["lines"], 2)

    def test_batch_bad_op(self):
        r = vd.batch([GRID], "bogus")
        self.assertFalse(r["results"][0]["ok"])

    def test_events_redacted(self):
        vd._audit("secret", "ghp_abcdefghijklmnop")
        joined = json.dumps(vd.events(50)["events"])
        self.assertIn("MASKED", joined)
        self.assertNotIn("abcdefghijklmnop", joined)

    def test_stats(self):
        r = vd.stats()
        self.assertEqual(len(r["upstreams"]), 4)

    def test_clean_guard(self):
        r = vd.clean("yes")
        self.assertFalse(r["ok"])

    def test_dispatcher_never_raises(self):
        r = vd.tool_vision_detect("bogus")
        self.assertFalse(r["ok"])

    def test_command_handler(self):
        out = vd.handle_vision_detect_command("vision_detect check")
        self.assertTrue(json.loads(out)["ok"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
