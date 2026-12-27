# -*- coding: utf-8 -*-
"""Tests for brain.scene_detect_layer — repo #24 (PySceneDetect BSD-3)."""
from __future__ import annotations

import json
import os
import shutil
import tempfile
import unittest

_TMP = tempfile.mkdtemp(prefix="scene_test_")
os.environ["OKTIMAS_SCENE_DIR"] = _TMP

from brain import scene_detect_layer as sd  # noqa: E402


def frames(change_at: int = 5, size: int = 12):
    out = []
    for i in range(size):
        level = 0.8 if i >= change_at else 0.05
        out.append({"hist": [level] * 16, "bright": 200.0 * level,
                    "edges": 0.1 if i < change_at else 0.7})
    return out


class SceneDetectTests(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(_TMP, ignore_errors=True)

    def test_check(self):
        r = sd.tool_scene_detect("check")
        self.assertTrue(r["ok"])
        self.assertEqual(r["license"], "BSD-3-Clause")

    def test_normalize(self):
        rows = sd.normalize_frames(frames(), max_frames=20)
        self.assertEqual(len(rows), 12)
        self.assertEqual(rows[0]["hist"], [0.05] * 16)

    def test_normalize_empty(self):
        r = sd.tool_scene_detect("detect", frames=[])
        self.assertFalse(r["ok"])

    def test_normalize_big_hist(self):
        r = sd.tool_scene_detect("detect", frames=[{"hist": [1] * 300}])
        self.assertFalse(r["ok"])

    def test_normalize_frame_cap(self):
        r = sd.tool_scene_detect("detect", frames=frames(size=20),
                                 ) if False else None
        with self.assertRaises(ValueError):
            sd.normalize_frames(frames(size=20), max_frames=5)

    def test_frame_score(self):
        a = {"hist": [0.0, 1.0], "bright": 0.0, "edges": 0.0}
        b = {"hist": [1.0, 0.0], "bright": 255.0, "edges": 1.0}
        self.assertGreater(sd.frame_score(a, b), 0.5)

    def test_content_detect(self):
        r = sd.tool_scene_detect("detect", detector="content",
                                 threshold=0.3, frames=frames())
        self.assertTrue(r["ok"])
        self.assertEqual([c["frame"] for c in r["cuts"]], [5])

    def test_content_no_cut(self):
        r = sd.tool_scene_detect("detect", detector="content",
                                 threshold=5.0, frames=frames())
        self.assertEqual(r["cuts"], [])

    def test_histogram_detect(self):
        r = sd.tool_scene_detect("detect", detector="histogram",
                                 threshold=0.3, frames=frames())
        self.assertEqual([c["frame"] for c in r["cuts"]], [5])

    def test_adaptive_detect(self):
        r = sd.tool_scene_detect("detect", detector="adaptive",
                                 threshold=0.2, frames=frames())
        self.assertTrue(r["ok"])
        self.assertTrue(any(c["frame"] == 5 for c in r["cuts"]))

    def test_bad_detector(self):
        r = sd.tool_scene_detect("detect", detector="evil", frames=frames())
        self.assertFalse(r["ok"])

    def test_bad_threshold(self):
        r = sd.tool_scene_detect("detect", threshold=0, frames=frames())
        self.assertFalse(r["ok"])

    def test_bad_fps(self):
        r = sd.tool_scene_detect("detect", fps=0, frames=frames())
        self.assertFalse(r["ok"])

    def test_scenes_builder(self):
        r = sd.tool_scene_detect("scenes", detector="content",
                                 threshold=0.3, frames=frames())
        self.assertTrue(r["ok"])
        self.assertEqual(r["cut_count"], 1)
        self.assertEqual(len(r["scenes"]), 2)
        self.assertEqual(r["scenes"][0]["end_frame"], 5)
        self.assertEqual(r["scenes"][1]["start_frame"], 5)

    def test_scenes_single(self):
        r = sd.tool_scene_detect("scenes", threshold=5.0, frames=frames())
        self.assertEqual(len(r["scenes"]), 1)
        self.assertEqual(r["scenes"][0]["duration"], 0.4)

    def test_export(self):
        r = sd.tool_scene_detect("export", name="clip1",
                                 threshold=0.3, frames=frames())
        self.assertTrue(r["ok"])
        self.assertEqual(len(r["token"]), 16)

    def test_events(self):
        sd.tool_scene_detect("detect", threshold=0.3, frames=frames())
        r = sd.tool_scene_detect("events", limit=10)
        self.assertTrue(r["ok"])
        self.assertGreater(r["count"], 0)

    def test_events_redacted(self):
        sd._audit("sensitive", "ghp_abcdefghijklmnop")
        joined = json.dumps(sd.tool_scene_detect("events", limit=50)["events"])
        self.assertIn("MASKED", joined)
        self.assertNotIn("abcdefghijklmnop", joined)

    def test_stats(self):
        r = sd.tool_scene_detect("stats")
        self.assertEqual(r["upstream"], "Breakthrough/PySceneDetect")
        self.assertEqual(len(r["detectors"]), 3)

    def test_frames_register(self):
        r = sd.frames_register("clipA", frames())
        self.assertTrue(r["ok"])
        self.assertEqual(len(sd.frames_get("clipA")), 12)

    def test_frames_get_missing(self):
        with self.assertRaises(KeyError):
            sd.frames_get("missing")

    def test_frames_register_bad_name(self):
        r = sd.tool_scene_detect("check")
        with self.assertRaises(ValueError):
            sd.frames_register("../evil", frames())

    def test_dispatcher_never_raises(self):
        r = sd.tool_scene_detect("bogus")
        self.assertFalse(r["ok"])

    def test_command_handler(self):
        out = sd.handle_scene_detect_command(
            "scene_detect stats")
        self.assertTrue(json.loads(out)["ok"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
