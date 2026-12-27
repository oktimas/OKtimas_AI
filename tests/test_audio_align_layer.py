# -*- coding: utf-8 -*-
"""Tests for brain.audio_align_layer — repos #26/#28."""
from __future__ import annotations

import json
import os
import shutil
import tempfile
import unittest

_TMP = tempfile.mkdtemp(prefix="audio_align_test_")
os.environ["OKTIMAS_AUDIO_ALIGN_DIR"] = _TMP

from brain import audio_align_layer as aa  # noqa: E402

TWO = [
    {"start": 0.0, "end": 2.0, "speaker": "S0", "text": "hello there"},
    {"start": 2.0, "end": 4.0, "speaker": "S1", "text": "salaam dosto"},
]


class AudioAlignTests(unittest.TestCase):
    def setUp(self):
        aa.clean("CLEAN ALL")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(_TMP, ignore_errors=True)

    def test_check(self):
        r = aa.tool_audio_align("check")
        self.assertTrue(r["ok"])
        self.assertEqual(len(r["upstreams"]), 2)
        self.assertIn("BSD-2", r["license"])

    def test_align_words_count(self):
        r = aa.tool_audio_align("align_words", text="one two three", duration=10.0)
        self.assertTrue(r["ok"])
        self.assertEqual(r["count"], 3)
        self.assertEqual(r["words"][0]["word"], "one")

    def test_align_words_monotonic(self):
        r = aa.align_words("alpha beta gamma delta", 8.0)["words"]
        self.assertEqual(r[0]["start"], 0.0)
        for a, b in zip(r, r[1:]):
            self.assertLessEqual(a["end"], b["start"] + 0.001)
        self.assertAlmostEqual(r[-1]["end"], 8.0, places=1)

    def test_align_words_punctuation_confidence(self):
        r = aa.align_words("hello, world", 4.0)["words"]
        self.assertLess(r[0]["confidence"], 1.0)
        self.assertEqual(r[1]["confidence"], 1.0)

    def test_align_words_zero_duration(self):
        r = aa.tool_audio_align("align_words", text="hi", duration=0)
        self.assertFalse(r["ok"])

    def test_align_words_empty(self):
        r = aa.tool_audio_align("align_words", text="!!!", duration=1)
        self.assertFalse(r["ok"])

    def test_align_words_url_reject(self):
        r = aa.tool_audio_align("align_words", text="https://x.test", duration=1)
        self.assertFalse(r["ok"])

    def test_align_segments_speaker_tag(self):
        r = aa.tool_audio_align("align_segments", model=TWO, duration=4.0)
        self.assertTrue(r["ok"])
        self.assertEqual(r["words"], 4)
        self.assertEqual({w["speaker"] for seg in r["segments"]
                          for w in seg["words"]}, {"S0", "S1"})

    def test_align_segments_time_shift(self):
        r = aa.align_segments(TWO, 4.0)
        self.assertGreaterEqual(r["segments"][1]["words"][0]["start"], 2.0)
        self.assertLessEqual(r["segments"][0]["words"][-1]["end"], 2.001)

    def test_align_segments_json_string(self):
        r = aa.align_segments(json.dumps(TWO), 4.0)
        self.assertEqual(r["words"], 4)

    def test_diarize_two_speakers(self):
        r = aa.tool_audio_align("diarize", model=TWO)
        self.assertTrue(r["ok"])
        self.assertEqual(r["count"], 2)
        self.assertEqual(r["speakers"], ["S0", "S1"])

    def test_diarize_merge_same(self):
        model = [
            {"start": 0.0, "end": 1.0, "speaker": "S0", "text": "ek"},
            {"start": 1.1, "end": 2.0, "speaker": "S0", "text": "do"},
        ]
        r = aa.diarize(model, gap=0.25)
        self.assertEqual(r["count"], 1)
        self.assertEqual(r["turns"][0]["text"], "ek do")
        self.assertEqual(r["turns"][0]["segments"], 2)

    def test_diarize_no_merge(self):
        model = [
            {"start": 0.0, "end": 1.0, "speaker": "S0", "text": "ek"},
            {"start": 1.1, "end": 2.0, "speaker": "S0", "text": "do"},
        ]
        r = aa.diarize(model, gap=0.25, merge_same_speaker=False)
        self.assertEqual(r["count"], 2)

    def test_diarize_overlap(self):
        model = [
            {"start": 0.0, "end": 2.0, "speaker": "S0", "text": "ek"},
            {"start": 1.0, "end": 3.0, "speaker": "S1", "text": "do"},
        ]
        r = aa.diarize(model)
        self.assertEqual(len(r["overlaps"]), 1)
        self.assertEqual(r["overlaps"][0]["seconds"], 1.0)

    def test_diarize_bad_gap(self):
        r = aa.tool_audio_align("diarize", model=TWO, gap=99.0)
        self.assertFalse(r["ok"])

    def test_diarize_bad_segment(self):
        r = aa.tool_audio_align("diarize", model=[
            {"start": 2.0, "end": 1.0, "speaker": "S0", "text": "x"}])
        self.assertFalse(r["ok"])

    def test_speaker_stats(self):
        r = aa.tool_audio_align("speaker_stats", model=TWO)
        self.assertTrue(r["ok"])
        self.assertEqual(len(r["speakers"]), 2)
        self.assertAlmostEqual(sum(s["share"] for s in r["speakers"]), 1.0, places=3)

    def test_batch(self):
        r = aa.tool_audio_align("batch", model=[TWO, TWO], batch_op="diarize")
        self.assertTrue(r["ok"])
        self.assertEqual(r["count"], 2)
        self.assertTrue(all(x["ok"] for x in r["results"]))

    def test_batch_align(self):
        r = aa.batch([TWO], 4.0, "align")
        self.assertEqual(r["results"][0]["words"], 4)

    def test_batch_bad_op(self):
        r = aa.batch([TWO], 4.0, "bogus")
        self.assertFalse(r["results"][0]["ok"])

    def test_events_redacted(self):
        aa._audit("secret", "sk-abcdefgh1234")
        joined = json.dumps(aa.events(50)["events"])
        self.assertIn("MASKED", joined)
        self.assertNotIn("abcdefgh1234", joined)

    def test_stats(self):
        r = aa.stats()
        self.assertEqual(len(r["upstreams"]), 2)

    def test_clean_guard(self):
        r = aa.clean("yes")
        self.assertFalse(r["ok"])

    def test_dispatcher_never_raises(self):
        r = aa.tool_audio_align("bogus")
        self.assertFalse(r["ok"])

    def test_command_handler(self):
        out = aa.handle_audio_align_command(
            "audio_align align_words hello world duration=4")
        data = json.loads(out)
        self.assertTrue(data["ok"])
        self.assertEqual(data["count"], 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
