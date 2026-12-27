# -*- coding: utf-8 -*-
"""Tests for brain.video_vl_layer — repos #33/#34/#35/#36/#37/#38."""
from __future__ import annotations

import json
import os
import shutil
import tempfile
import unittest

_TMP = tempfile.mkdtemp(prefix="video_vl_test_")
os.environ["OKTIMAS_VIDEO_VL_DIR"] = _TMP

from brain import video_vl_layer as vv  # noqa: E402

TAGS = {"scene": "a busy street", "objects": ["car", "dog"],
        "actions": ["running"], "text": "OPEN", "mood": "calm"}
CLIPS = [
    {"id": "c1", "text": "a red car drives past", "tags": "car street",
     "start": 0.0, "end": 2.0},
    {"id": "c2", "text": "a dog runs in the park", "tags": "dog park",
     "start": 2.0, "end": 4.0},
]


class VideoVlTests(unittest.TestCase):
    def setUp(self):
        vv.clean("CLEAN ALL")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(_TMP, ignore_errors=True)

    def test_check(self):
        r = vv.tool_video_vl("check")
        self.assertTrue(r["ok"])
        self.assertEqual(len(r["upstreams"]), 6)
        self.assertIn("Apache", r["license"])

    def test_sample_frames(self):
        r = vv.tool_video_vl("frames", duration=5.0, fps=1.0)
        self.assertTrue(r["ok"])
        self.assertEqual(r["count"], 5)
        self.assertEqual(r["timestamps"], [0.0, 1.0, 2.0, 3.0, 4.0])

    def test_sample_frames_fractional_step(self):
        r = vv.sample_frames(5.0, 2.0)
        self.assertEqual(r["count"], 10)
        self.assertEqual(r["timestamps"][1], 0.5)

    def test_sample_frames_limit(self):
        r = vv.sample_frames(1000.0, 120.0, 3)
        self.assertEqual(r["count"], 3)

    def test_sample_frames_bad_fps(self):
        r = vv.tool_video_vl("frames", duration=5.0, fps=0.0)
        self.assertFalse(r["ok"])

    def test_caption_brief(self):
        r = vv.tool_video_vl("caption", tags=TAGS)
        self.assertTrue(r["ok"])
        self.assertEqual(r["caption"], "a busy street with car, dog — running")
        self.assertEqual(r["source"], "template")

    def test_caption_detailed(self):
        r = vv.caption(TAGS, "detailed")
        self.assertIn("On-screen text: OPEN", r["caption"])
        self.assertIn("Visible: car, dog", r["caption"])

    def test_caption_mood(self):
        r = vv.caption(TAGS, "mood")
        self.assertIn("calm mood", r["caption"])

    def test_caption_bad_style(self):
        r = vv.tool_video_vl("caption", tags=TAGS, style="bogus")
        self.assertFalse(r["ok"])

    def test_caption_injected_model(self):
        r = vv.caption(TAGS, model=lambda t: "injected result")
        self.assertEqual(r["source"], "injected")
        self.assertEqual(r["caption"], "injected result")

    def test_caption_bad_model(self):
        with self.assertRaises(ValueError):
            vv.caption(TAGS, model="not callable")

    def test_index_clips(self):
        r = vv.tool_video_vl("index", clips=CLIPS)
        self.assertTrue(r["ok"])
        self.assertEqual(r["count"], 2)
        self.assertEqual(r["ids"], ["c1", "c2"])

    def test_index_clips_replace(self):
        vv.index_clips(CLIPS)
        r = vv.index_clips([CLIPS[0]], replace=True)
        self.assertEqual(r["count"], 1)

    def test_index_clips_bad(self):
        r = vv.tool_video_vl("index", clips=[])
        self.assertFalse(r["ok"])

    def test_search_ranking(self):
        vv.index_clips(CLIPS)
        r = vv.tool_video_vl("search", query="red car", top_k=2)
        self.assertTrue(r["ok"])
        self.assertEqual(r["results"][0]["id"], "c1")

    def test_search_empty_query(self):
        vv.index_clips(CLIPS)
        r = vv.tool_video_vl("search", query="")
        self.assertFalse(r["ok"])

    def test_search_without_index(self):
        r = vv.search("anything")
        self.assertEqual(r["count"], 0)

    def test_summarize(self):
        r = vv.tool_video_vl("summarize", clips=CLIPS, sentences=1)
        self.assertTrue(r["ok"])
        self.assertEqual(r["count"], 1)
        self.assertTrue(r["summary"])

    def test_summarize_bad(self):
        r = vv.tool_video_vl("summarize", clips=[])
        self.assertFalse(r["ok"])

    def test_visual_qa_extractive(self):
        vv.index_clips(CLIPS)
        r = vv.tool_video_vl("qa", question="car")
        self.assertTrue(r["ok"])
        self.assertEqual(r["source"], "extractive")
        self.assertIn("car", r["answer"])

    def test_visual_qa_injected(self):
        vv.index_clips(CLIPS)
        r = vv.visual_qa("dog", model=lambda q, e: "a dog runs")
        self.assertEqual(r["answer"], "a dog runs")
        self.assertEqual(r["source"], "injected")

    def test_visual_qa_no_index(self):
        r = vv.visual_qa("car")
        self.assertEqual(r["answer"], "no indexed clips")

    def test_batch_frames(self):
        r = vv.tool_video_vl("batch", clips=[1.0, 2.0], batch_op="frames")
        self.assertTrue(r["ok"])
        self.assertEqual(r["count"], 2)
        self.assertTrue(all(x["ok"] for x in r["results"]))

    def test_batch_bad_op(self):
        r = vv.batch([TAGS], "bogus")
        self.assertFalse(r["results"][0]["ok"])

    def test_events_redacted(self):
        vv._audit("secret", "sk-abcdefgh1234")
        joined = json.dumps(vv.events(50)["events"])
        self.assertIn("MASKED", joined)
        self.assertNotIn("abcdefgh1234", joined)

    def test_stats(self):
        vv.index_clips(CLIPS)
        r = vv.stats()
        self.assertEqual(r["indexed"], 2)
        self.assertEqual(len(r["upstreams"]), 6)

    def test_clean_guard(self):
        r = vv.clean("yes")
        self.assertFalse(r["ok"])

    def test_dispatcher_never_raises(self):
        r = vv.tool_video_vl("bogus")
        self.assertFalse(r["ok"])

    def test_command_handler(self):
        out = vv.handle_video_vl_command("video_vl check")
        self.assertTrue(json.loads(out)["ok"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
