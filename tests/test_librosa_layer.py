"""Librosa Layer tests — brain/librosa_layer.py (Wave 38, ISC port)."""
import json
import math
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.librosa_layer import (
    handle_librosa_command, tool_librosa, op_check, op_version, op_ops,
    op_load, op_stats, op_stft, op_mfcc, op_chroma, op_spectral, op_tempo,
    op_onset, op_time_stretch, op_pitch_shift, op_segment, op_compare,
    op_display, new_state, load_state, save_state, LibrosaError,
    _parse_samples, _rms, _zero_crossings, _stft, _mfcc, _chroma,
    _spectral_features, _tempo, _onset, _time_stretch, _pitch_shift,
    _cosine_sim,
)


class LibrosaLayerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        import brain.librosa_layer as lr
        self._orig_state = lr.state_path
        self._orig_audit = lr.audit_path
        lr.state_path = lambda: Path(self.tmp.name) / "librosa_state.json"
        lr.audit_path = lambda: Path(self.tmp.name) / "librosa_audit.jsonl"

    def tearDown(self):
        import brain.librosa_layer as lr
        lr.state_path = self._orig_state
        lr.audit_path = self._orig_audit

    def test_check(self):
        r = op_check()
        self.assertTrue(r["ok"])
        self.assertEqual(r["tool"], "librosa")
        self.assertIn("mfcc", r["ops"])

    def test_version(self):
        r = op_version()
        self.assertTrue(r["ok"])
        self.assertEqual(r["tool"], "librosa")

    def test_ops(self):
        r = op_ops()
        self.assertTrue(r["ok"])
        self.assertIn("mfcc", r["features"])
        self.assertIn("time_stretch", r["effects"])

    def test_parse_samples(self):
        self.assertEqual(_parse_samples("[1,2,3]"), [1.0, 2.0, 3.0])
        self.assertEqual(_parse_samples("5"), [5.0])
        with self.assertRaises(LibrosaError):
            _parse_samples("not json")

    def test_rms(self):
        self.assertAlmostEqual(_rms([3.0, 4.0]), 3.5355339059327378, places=4)
        self.assertEqual(_rms([]), 0.0)

    def test_zero_crossings(self):
        self.assertEqual(_zero_crossings([1.0, -1.0, 1.0, -1.0]), 3)
        self.assertEqual(_zero_crossings([1.0, 1.0, 1.0]), 0)

    def test_stft(self):
        samples = [0.1 * math.sin(2 * math.pi * i / 100) for i in range(4096)]
        frames = _stft(samples, 2048, 512)
        self.assertTrue(len(frames) > 0)
        self.assertTrue(len(frames[0]) > 0)

    def test_mfcc(self):
        samples = [0.1 * math.sin(2 * math.pi * i / 100) for i in range(4096)]
        m = _mfcc(samples, 13)
        self.assertEqual(len(m), 13)

    def test_chroma(self):
        samples = [0.1 * math.sin(2 * math.pi * i / 100) for i in range(4096)]
        c = _chroma(samples)
        self.assertEqual(len(c), 12)

    def test_spectral_features(self):
        samples = [0.1 * math.sin(2 * math.pi * i / 100) for i in range(4096)]
        f = _spectral_features(samples)
        self.assertIn("centroid", f)
        self.assertIn("bandwidth", f)
        self.assertIn("rolloff", f)
        self.assertIn("contrast", f)

    def test_tempo(self):
        samples = [0.1 * math.sin(2 * math.pi * i / 100) for i in range(8192)]
        t = _tempo(samples, 22050)
        self.assertTrue(t >= 0)

    def test_onset(self):
        samples = [0.0] * 2000 + [1.0] * 2000 + [0.0] * 2000
        onsets = _onset(samples)
        self.assertTrue(len(onsets) >= 0)

    def test_time_stretch(self):
        samples = [float(i) for i in range(100)]
        out = _time_stretch(samples, 2.0)
        self.assertEqual(len(out), 50)
        out2 = _time_stretch(samples, 1.0)
        self.assertEqual(out2, samples)

    def test_pitch_shift(self):
        samples = [float(i) for i in range(100)]
        out = _pitch_shift(samples, 12)  # one octave up -> half length
        self.assertTrue(len(out) < len(samples))

    def test_cosine_sim(self):
        self.assertAlmostEqual(_cosine_sim([1, 0], [1, 0]), 1.0)
        self.assertAlmostEqual(_cosine_sim([1, 0], [0, 1]), 0.0)

    def test_load(self):
        state = new_state()
        r = op_load(state, "[0.1,0.2,0.3]", "22050")
        self.assertTrue(r["ok"])
        self.assertEqual(r["y_len"], 3)
        self.assertEqual(r["sr"], 22050)

    def test_stats(self):
        state = new_state()
        r = op_stats(state, "[3,4]")
        self.assertTrue(r["ok"])
        self.assertAlmostEqual(r["rms"], 3.5355339059327378, places=4)
        self.assertEqual(r["peak"], 4.0)
        self.assertEqual(r["samples"], 2)

    def test_chroma_op(self):
        state = new_state()
        samples = json.dumps([0.1 * math.sin(2 * math.pi * i / 100)
                              for i in range(4096)])
        r = op_chroma(state, samples)
        self.assertTrue(r["ok"])
        self.assertEqual(len(r["chroma"]), 12)

    def test_spectral_op(self):
        state = new_state()
        samples = json.dumps([0.1 * math.sin(2 * math.pi * i / 100)
                              for i in range(4096)])
        r = op_spectral(state, samples)
        self.assertTrue(r["ok"])
        self.assertIn("centroid", r)

    def test_tempo_op(self):
        state = new_state()
        samples = json.dumps([0.1 * math.sin(2 * math.pi * i / 100)
                              for i in range(8192)])
        r = op_tempo(state, samples, "22050")
        self.assertTrue(r["ok"])
        self.assertIn("tempo", r)

    def test_onset_op(self):
        state = new_state()
        samples = json.dumps([0.0] * 2000 + [1.0] * 2000 + [0.0] * 2000)
        r = op_onset(state, samples)
        self.assertTrue(r["ok"])
        self.assertIn("count", r)

    def test_time_stretch_op(self):
        state = new_state()
        samples = json.dumps([float(i) for i in range(100)])
        r = op_time_stretch(state, samples, "2.0")
        self.assertTrue(r["ok"])
        self.assertEqual(r["y_len_out"], 50)

    def test_pitch_shift_op(self):
        state = new_state()
        samples = json.dumps([float(i) for i in range(100)])
        r = op_pitch_shift(state, samples, "12")
        self.assertTrue(r["ok"])

    def test_segment(self):
        state = new_state()
        samples = json.dumps([0.0] * 2000 + [1.0] * 2000 + [0.0] * 2000)
        r = op_segment(state, samples)
        self.assertTrue(r["ok"])
        self.assertIn("segments", r)

    def test_compare(self):
        state = new_state()
        y1 = json.dumps([0.1 * math.sin(2 * math.pi * i / 100)
                         for i in range(4096)])
        y2 = json.dumps([0.1 * math.sin(2 * math.pi * i / 100)
                         for i in range(4096)])
        r = op_compare(state, y1, y2)
        self.assertTrue(r["ok"])
        self.assertAlmostEqual(r["similarity"], 1.0)

    def test_display_ascii(self):
        state = new_state()
        samples = json.dumps([0.1 * math.sin(2 * math.pi * i / 10)
                              for i in range(200)])
        r = op_display(state, samples, "ascii")
        self.assertTrue(r["ok"])
        self.assertEqual(r["format"], "ascii")

    def test_display_json(self):
        state = new_state()
        samples = json.dumps([0.1, 0.2, 0.3])
        r = op_display(state, samples, "json")
        self.assertTrue(r["ok"])
        self.assertEqual(r["format"], "json")
        self.assertEqual(r["samples"], [0.1, 0.2, 0.3])

    def test_report_stats(self):
        state = new_state()
        op_load(state, "[0.1,0.2]", "22050")
        r = handle_librosa_command("report")
        self.assertTrue(r["ok"])
        self.assertEqual(r["audio"], 1)
        r = handle_librosa_command("stats")
        self.assertTrue(r["ok"])

    def test_clean_confirm_gated(self):
        r = handle_librosa_command("clean")
        self.assertFalse(r["ok"])
        r = handle_librosa_command("clean", confirm="yes")
        self.assertTrue(r["ok"])

    def test_state_persist(self):
        import brain.librosa_layer as lr
        s = lr.new_state()
        lr.save_state(s)
        s2 = lr.load_state()
        self.assertEqual(s2["version"], 1)


class LibrosaDispatcherTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        import brain.librosa_layer as lr
        self._orig_state = lr.state_path
        self._orig_audit = lr.audit_path
        lr.state_path = lambda: Path(self.tmp.name) / "librosa_state.json"
        lr.audit_path = lambda: Path(self.tmp.name) / "librosa_audit.jsonl"

    def tearDown(self):
        import brain.librosa_layer as lr
        lr.state_path = self._orig_state
        lr.audit_path = self._orig_audit

    def test_tool_librosa_stats(self):
        out = tool_librosa(op="stats", y_json="[3,4]")
        self.assertIn("rms", out)

    def test_tool_librosa_mfcc(self):
        samples = json.dumps([0.1 * math.sin(2 * math.pi * i / 100)
                              for i in range(4096)])
        out = tool_librosa(op="mfcc", y_json=samples, n_mfcc="13")
        self.assertIn("mfcc", out)

    def test_tool_librosa_chroma(self):
        samples = json.dumps([0.1 * math.sin(2 * math.pi * i / 100)
                              for i in range(4096)])
        out = tool_librosa(op="chroma", y_json=samples)
        self.assertIn("chroma", out)

    def test_tool_librosa_tempo(self):
        samples = json.dumps([0.1 * math.sin(2 * math.pi * i / 100)
                              for i in range(8192)])
        out = tool_librosa(op="tempo", y_json=samples, sr="22050")
        self.assertIn("tempo", out)

    def test_tool_librosa_unknown_op(self):
        out = tool_librosa(op="bogus")
        self.assertIn("❌", out)


if __name__ == "__main__":
    unittest.main()
