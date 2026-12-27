"""MuseScore Layer tests — brain/musescore_layer.py (Wave 37, GPL-3.0-or-later port)."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.musescore_layer import (
    handle_musescore_command, tool_musescore, op_check, op_version, op_ops,
    op_score_new, op_score_list, op_score_show, op_part_add, op_measure_add,
    op_note_add, op_rest_add, op_chord_add, op_dynamic_add, op_tempo_add,
    op_export, op_validate, new_state, load_state, save_state, MuseScoreError,
)


class MuseScoreLayerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        import brain.musescore_layer as ms
        self._orig_state = ms.state_path
        self._orig_audit = ms.audit_path
        ms.state_path = lambda: Path(self.tmp.name) / "musescore_state.json"
        ms.audit_path = lambda: Path(self.tmp.name) / "musescore_audit.jsonl"

    def tearDown(self):
        import brain.musescore_layer as ms
        ms.state_path = self._orig_state
        ms.audit_path = self._orig_audit

    def test_check(self):
        r = op_check()
        self.assertTrue(r["ok"])
        self.assertEqual(r["tool"], "musescore")
        self.assertIn("export", r["ops"])

    def test_version(self):
        r = op_version()
        self.assertTrue(r["ok"])
        self.assertEqual(r["tool"], "musescore")

    def test_ops(self):
        r = op_ops()
        self.assertTrue(r["ok"])
        self.assertIn("xml", r["formats"])
        self.assertIn("abc", r["formats"])
        self.assertIn("json", r["formats"])

    def test_score_new(self):
        state = new_state()
        r = op_score_new(state, "My Song", "Ali")
        self.assertTrue(r["ok"])
        self.assertEqual(r["score"]["title"], "My Song")
        self.assertEqual(r["score"]["composer"], "Ali")
        self.assertIsNotNone(r["score"]["id"])

    def test_score_new_empty(self):
        state = new_state()
        with self.assertRaises(MuseScoreError):
            op_score_new(state, "")

    def test_score_list(self):
        state = new_state()
        op_score_new(state, "A")
        op_score_new(state, "B")
        r = op_score_list(state)
        self.assertTrue(r["ok"])
        self.assertEqual(r["count"], 2)

    def test_score_show(self):
        state = new_state()
        r = op_score_new(state, "Song")
        sid = r["score"]["id"]
        r2 = op_score_show(state, sid)
        self.assertTrue(r2["ok"])
        self.assertEqual(r2["score"]["id"], sid)

    def test_score_show_missing(self):
        state = new_state()
        with self.assertRaises(MuseScoreError):
            op_score_show(state, "nope")

    def test_part_add(self):
        state = new_state()
        r = op_score_new(state, "S")
        sid = r["score"]["id"]
        r2 = op_part_add(state, sid, "Piano")
        self.assertTrue(r2["ok"])
        self.assertEqual(r2["part"]["instrument"], "Piano")

    def test_part_add_empty_instrument(self):
        state = new_state()
        r = op_score_new(state, "S")
        sid = r["score"]["id"]
        with self.assertRaises(MuseScoreError):
            op_part_add(state, sid, "")

    def test_part_add_missing_score(self):
        state = new_state()
        with self.assertRaises(MuseScoreError):
            op_part_add(state, "nope", "Piano")

    def test_measure_add(self):
        state = new_state()
        r = op_score_new(state, "S")
        sid = r["score"]["id"]
        pr = op_part_add(state, sid, "Piano")
        pid = pr["part"]["id"]
        r2 = op_measure_add(state, sid, pid, "4/4")
        self.assertTrue(r2["ok"])
        self.assertEqual(r2["measure"]["time_sig"], "4/4")

    def test_note_add(self):
        state = new_state()
        r = op_score_new(state, "S")
        sid = r["score"]["id"]
        pr = op_part_add(state, sid, "Piano")
        pid = pr["part"]["id"]
        mr = op_measure_add(state, sid, pid, "4/4")
        mid = mr["measure"]["id"]
        r2 = op_note_add(state, sid, pid, mid, "C4", "1.0")
        self.assertTrue(r2["ok"])
        self.assertEqual(r2["note"]["pitch"], "C4")
        self.assertEqual(r2["note"]["duration"], 1.0)

    def test_note_add_bad_duration(self):
        state = new_state()
        r = op_score_new(state, "S")
        sid = r["score"]["id"]
        pr = op_part_add(state, sid, "Piano")
        pid = pr["part"]["id"]
        mr = op_measure_add(state, sid, pid, "4/4")
        mid = mr["measure"]["id"]
        with self.assertRaises(MuseScoreError):
            op_note_add(state, sid, pid, mid, "C4", "abc")

    def test_rest_add(self):
        state = new_state()
        r = op_score_new(state, "S")
        sid = r["score"]["id"]
        pr = op_part_add(state, sid, "Piano")
        pid = pr["part"]["id"]
        mr = op_measure_add(state, sid, pid, "4/4")
        mid = mr["measure"]["id"]
        r2 = op_rest_add(state, sid, pid, mid, "0.5")
        self.assertTrue(r2["ok"])
        self.assertEqual(r2["rest"]["type"], "rest")
        self.assertEqual(r2["rest"]["duration"], 0.5)

    def test_chord_add(self):
        state = new_state()
        r = op_score_new(state, "S")
        sid = r["score"]["id"]
        pr = op_part_add(state, sid, "Piano")
        pid = pr["part"]["id"]
        mr = op_measure_add(state, sid, pid, "4/4")
        mid = mr["measure"]["id"]
        r2 = op_chord_add(state, sid, pid, mid, "C4,E4,G4", "1.0")
        self.assertTrue(r2["ok"])
        self.assertEqual(r2["chord"]["type"], "chord")
        self.assertEqual(r2["chord"]["pitches"], ["C4", "E4", "G4"])

    def test_dynamic_add(self):
        state = new_state()
        r = op_score_new(state, "S")
        sid = r["score"]["id"]
        pr = op_part_add(state, sid, "Piano")
        pid = pr["part"]["id"]
        mr = op_measure_add(state, sid, pid, "4/4")
        mid = mr["measure"]["id"]
        r2 = op_dynamic_add(state, sid, pid, mid, "f", "2.0")
        self.assertTrue(r2["ok"])
        self.assertEqual(r2["dynamic"]["marking"], "f")

    def test_dynamic_add_bad_marking(self):
        state = new_state()
        r = op_score_new(state, "S")
        sid = r["score"]["id"]
        pr = op_part_add(state, sid, "Piano")
        pid = pr["part"]["id"]
        mr = op_measure_add(state, sid, pid, "4/4")
        mid = mr["measure"]["id"]
        with self.assertRaises(MuseScoreError):
            op_dynamic_add(state, sid, pid, mid, "loud", "0")

    def test_tempo_add(self):
        state = new_state()
        r = op_score_new(state, "S")
        sid = r["score"]["id"]
        r2 = op_tempo_add(state, sid, "140")
        self.assertTrue(r2["ok"])
        self.assertEqual(r2["tempo"], 140.0)

    def test_tempo_add_bad(self):
        state = new_state()
        r = op_score_new(state, "S")
        sid = r["score"]["id"]
        with self.assertRaises(MuseScoreError):
            op_tempo_add(state, sid, "fast")

    def test_export_json(self):
        state = new_state()
        r = op_score_new(state, "S")
        sid = r["score"]["id"]
        r2 = op_export(state, sid, "json")
        self.assertTrue(r2["ok"])
        self.assertEqual(r2["format"], "json")
        parsed = json.loads(r2["result"])
        self.assertEqual(parsed["score"]["title"], "S")

    def test_export_abc(self):
        state = new_state()
        r = op_score_new(state, "Song")
        sid = r["score"]["id"]
        r2 = op_export(state, sid, "abc")
        self.assertTrue(r2["ok"])
        self.assertEqual(r2["format"], "abc")
        self.assertIn("X:1", r2["result"])
        self.assertIn("T:Song", r2["result"])

    def test_export_xml(self):
        state = new_state()
        r = op_score_new(state, "Song")
        sid = r["score"]["id"]
        r2 = op_export(state, sid, "xml")
        self.assertTrue(r2["ok"])
        self.assertEqual(r2["format"], "xml")
        self.assertIn("<score-partwise", r2["result"])

    def test_export_bad_fmt(self):
        state = new_state()
        r = op_score_new(state, "S")
        sid = r["score"]["id"]
        with self.assertRaises(MuseScoreError):
            op_export(state, sid, "pdf")

    def test_validate(self):
        state = new_state()
        r = op_score_new(state, "S")
        sid = r["score"]["id"]
        r2 = op_validate(state, sid)
        self.assertTrue(r2["ok"])
        self.assertFalse(r2["valid"])

    def test_validate_with_content(self):
        state = new_state()
        r = op_score_new(state, "S")
        sid = r["score"]["id"]
        pr = op_part_add(state, sid, "Piano")
        pid = pr["part"]["id"]
        mr = op_measure_add(state, sid, pid, "4/4")
        mid = mr["measure"]["id"]
        op_note_add(state, sid, pid, mid, "C4", "1.0")
        r2 = op_validate(state, sid)
        self.assertTrue(r2["ok"])
        self.assertTrue(r2["valid"])

    def test_report_stats(self):
        state = new_state()
        op_score_new(state, "S")
        r = handle_musescore_command("report")
        self.assertTrue(r["ok"])
        self.assertEqual(r["scores"], 1)
        r = handle_musescore_command("stats")
        self.assertTrue(r["ok"])

    def test_clean_confirm_gated(self):
        r = handle_musescore_command("clean")
        self.assertFalse(r["ok"])
        r = handle_musescore_command("clean", confirm="yes")
        self.assertTrue(r["ok"])

    def test_state_persist(self):
        import brain.musescore_layer as ms
        s = ms.new_state()
        ms.save_state(s)
        s2 = ms.load_state()
        self.assertEqual(s2["version"], 1)


class MuseScoreDispatcherTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        import brain.musescore_layer as ms
        self._orig_state = ms.state_path
        self._orig_audit = ms.audit_path
        ms.state_path = lambda: Path(self.tmp.name) / "musescore_state.json"
        ms.audit_path = lambda: Path(self.tmp.name) / "musescore_audit.jsonl"

    def tearDown(self):
        import brain.musescore_layer as ms
        ms.state_path = self._orig_state
        ms.audit_path = self._orig_audit

    def test_tool_musescore_score_new(self):
        out = tool_musescore(op="score_new", title="My Song")
        self.assertIn("My Song", out)

    def test_tool_musescore_part_add(self):
        r = handle_musescore_command("score_new", title="S")
        sid = r["score"]["id"]
        out = tool_musescore(op="part_add", score_id=sid, instrument="Guitar")
        self.assertIn("Guitar", out)

    def test_tool_musescore_export(self):
        r = handle_musescore_command("score_new", title="S")
        sid = r["score"]["id"]
        out = tool_musescore(op="export", score_id=sid, format="json")
        self.assertIn("json", out.lower())

    def test_tool_musescore_unknown_op(self):
        out = tool_musescore(op="bogus")
        self.assertIn("❌", out)


if __name__ == "__main__":
    unittest.main()
