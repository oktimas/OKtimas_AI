"""Code.org Layer tests — brain/codeorg_layer.py (Wave 35, BSD-3-Clause port)."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.codeorg_layer import (
    handle_codeorg_command, tool_codeorg, op_check, op_version, op_ops,
    op_course_list, op_course_show, op_lesson_list, op_lesson_show,
    op_puzzle_list, op_puzzle_show, op_student_add, op_student_list,
    op_student_show, op_progress, op_run_puzzle, op_concept_list,
    op_concept_show, op_hint, op_env_list, op_env_show, new_state,
    load_state, save_state, CodeOrgError,
)


class CodeOrgLayerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        import brain.codeorg_layer as co
        self._orig_state = co.state_path
        self._orig_audit = co.audit_path
        co.state_path = lambda: Path(self.tmp.name) / "codeorg_state.json"
        co.audit_path = lambda: Path(self.tmp.name) / "codeorg_audit.jsonl"

    def tearDown(self):
        import brain.codeorg_layer as co
        co.state_path = self._orig_state
        co.audit_path = self._orig_audit

    def test_check(self):
        r = op_check()
        self.assertTrue(r["ok"])
        self.assertEqual(r["tool"], "codeorg")
        self.assertIn("run_puzzle", r["ops"])

    def test_version(self):
        r = op_version()
        self.assertTrue(r["ok"])
        self.assertEqual(r["tool"], "codeorg")

    def test_ops(self):
        r = op_ops()
        self.assertTrue(r["ok"])
        self.assertIn("csf-a", r["courses"])
        self.assertIn("sequencing", r["concepts"])
        self.assertIn("applab", r["envs"])

    def test_course_list(self):
        state = new_state()
        r = op_course_list(state)
        self.assertTrue(r["ok"])
        self.assertTrue(r["count"] > 0)
        ids = [c["id"] for c in r["courses"]]
        self.assertIn("csf-a", ids)
        self.assertIn("hour", ids)

    def test_course_show(self):
        state = new_state()
        r = op_course_show(state, "csf-a")
        self.assertTrue(r["ok"])
        self.assertEqual(r["course"]["id"], "csf-a")
        self.assertEqual(r["course"]["name"], "CS Fundamentals A")

    def test_course_show_missing(self):
        state = new_state()
        with self.assertRaises(CodeOrgError):
            op_course_show(state, "nope")

    def test_lesson_list(self):
        state = new_state()
        r = op_lesson_list(state, "csf-a")
        self.assertTrue(r["ok"])
        self.assertTrue(r["count"] > 0)

    def test_lesson_list_bad_course(self):
        state = new_state()
        with self.assertRaises(CodeOrgError):
            op_lesson_list(state, "nope")

    def test_lesson_show(self):
        state = new_state()
        r = op_lesson_show(state, "csf-a", "a1")
        self.assertTrue(r["ok"])
        self.assertEqual(r["lesson"]["id"], "a1")

    def test_lesson_show_missing(self):
        state = new_state()
        with self.assertRaises(CodeOrgError):
            op_lesson_show(state, "csf-a", "nope")

    def test_puzzle_list(self):
        state = new_state()
        r = op_puzzle_list(state, "a1")
        self.assertTrue(r["ok"])
        self.assertEqual(r["lesson"], "a1")
        self.assertTrue(r["count"] > 0)

    def test_puzzle_show(self):
        state = new_state()
        r = op_puzzle_show(state, "a1", "a1-p1")
        self.assertTrue(r["ok"])
        self.assertEqual(r["puzzle"]["id"], "a1-p1")
        self.assertIn("solution_blocks", r["puzzle"])

    def test_puzzle_show_missing(self):
        state = new_state()
        with self.assertRaises(CodeOrgError):
            op_puzzle_show(state, "a1", "nope")

    def test_student_add(self):
        state = new_state()
        r = op_student_add(state, "Ali")
        self.assertTrue(r["ok"])
        self.assertEqual(r["student"]["name"], "Ali")
        self.assertIsNotNone(r["student"]["id"])

    def test_student_add_duplicate(self):
        state = new_state()
        op_student_add(state, "Ali")
        with self.assertRaises(CodeOrgError):
            op_student_add(state, "Ali")

    def test_student_add_case_insensitive_dup(self):
        state = new_state()
        op_student_add(state, "Ali")
        with self.assertRaises(CodeOrgError):
            op_student_add(state, "ALI")

    def test_student_add_empty(self):
        state = new_state()
        with self.assertRaises(CodeOrgError):
            op_student_add(state, "")

    def test_student_list(self):
        state = new_state()
        op_student_add(state, "Ali")
        op_student_add(state, "Sara")
        r = op_student_list(state)
        self.assertTrue(r["ok"])
        self.assertEqual(r["count"], 2)

    def test_student_show(self):
        state = new_state()
        r = op_student_add(state, "Ali")
        sid = r["student"]["id"]
        r2 = op_student_show(state, sid)
        self.assertTrue(r2["ok"])
        self.assertEqual(r2["student"]["name"], "Ali")

    def test_student_show_missing(self):
        state = new_state()
        with self.assertRaises(CodeOrgError):
            op_student_show(state, "nope")

    def test_progress(self):
        state = new_state()
        r = op_student_add(state, "Ali")
        sid = r["student"]["id"]
        r2 = op_progress(state, sid, "csf-a", "a1", "a1-p1", "completed")
        self.assertTrue(r2["ok"])
        self.assertEqual(r2["status"], "completed")
        self.assertEqual(r2["puzzle"], "a1-p1")

    def test_progress_missing_student(self):
        state = new_state()
        with self.assertRaises(CodeOrgError):
            op_progress(state, "nope", "csf-a", "a1", "a1-p1", "completed")

    def test_run_puzzle_correct(self):
        state = new_state()
        blocks = json.dumps(["move_forward", "move_forward", "move_forward"])
        r = op_run_puzzle(state, "a1-p1", blocks)
        self.assertTrue(r["ok"])
        self.assertTrue(r["correct"])

    def test_run_puzzle_incorrect(self):
        state = new_state()
        blocks = json.dumps(["turn_right", "move_forward"])
        r = op_run_puzzle(state, "a1-p1", blocks)
        self.assertTrue(r["ok"])
        self.assertFalse(r["correct"])

    def test_run_puzzle_missing(self):
        state = new_state()
        with self.assertRaises(CodeOrgError):
            op_run_puzzle(state, "nope", "[]")

    def test_run_puzzle_bad_json(self):
        state = new_state()
        with self.assertRaises(CodeOrgError):
            op_run_puzzle(state, "a1-p1", "not json")

    def test_concept_list(self):
        state = new_state()
        r = op_concept_list(state)
        self.assertTrue(r["ok"])
        self.assertTrue(r["count"] > 0)
        ids = [c["id"] for c in r["concepts"]]
        self.assertIn("sequencing", ids)
        self.assertIn("loops", ids)

    def test_concept_show(self):
        state = new_state()
        r = op_concept_show(state, "loops")
        self.assertTrue(r["ok"])
        self.assertEqual(r["concept"]["id"], "loops")

    def test_concept_show_missing(self):
        state = new_state()
        with self.assertRaises(CodeOrgError):
            op_concept_show(state, "nope")

    def test_hint(self):
        state = new_state()
        r = op_hint(state, "a1-p1")
        self.assertTrue(r["ok"])
        self.assertTrue(r["hint"])

    def test_hint_missing(self):
        state = new_state()
        with self.assertRaises(CodeOrgError):
            op_hint(state, "nope")

    def test_env_list(self):
        state = new_state()
        r = op_env_list(state)
        self.assertTrue(r["ok"])
        self.assertTrue(r["count"] > 0)
        ids = [e["id"] for e in r["envs"]]
        self.assertIn("applab", ids)
        self.assertIn("gamelab", ids)

    def test_env_show(self):
        state = new_state()
        r = op_env_show(state, "weblab")
        self.assertTrue(r["ok"])
        self.assertEqual(r["env"]["id"], "weblab")

    def test_env_show_missing(self):
        state = new_state()
        with self.assertRaises(CodeOrgError):
            op_env_show(state, "nope")

    def test_report_stats(self):
        state = new_state()
        op_student_add(state, "Ali")
        r = handle_codeorg_command("report")
        self.assertTrue(r["ok"])
        self.assertEqual(r["courses"], 10)
        self.assertEqual(r["students"], 1)
        r = handle_codeorg_command("stats")
        self.assertTrue(r["ok"])

    def test_clean_confirm_gated(self):
        r = handle_codeorg_command("clean")
        self.assertFalse(r["ok"])
        r = handle_codeorg_command("clean", confirm="yes")
        self.assertTrue(r["ok"])

    def test_state_persist(self):
        import brain.codeorg_layer as co
        s = co.new_state()
        co.save_state(s)
        s2 = co.load_state()
        self.assertEqual(s2["version"], 1)


class CodeOrgDispatcherTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        import brain.codeorg_layer as co
        self._orig_state = co.state_path
        self._orig_audit = co.audit_path
        co.state_path = lambda: Path(self.tmp.name) / "codeorg_state.json"
        co.audit_path = lambda: Path(self.tmp.name) / "codeorg_audit.jsonl"

    def tearDown(self):
        import brain.codeorg_layer as co
        co.state_path = self._orig_state
        co.audit_path = self._orig_audit

    def test_tool_codeorg_course_list(self):
        out = tool_codeorg(op="course_list")
        self.assertIn("CS Fundamentals", out)

    def test_tool_codeorg_student_add(self):
        out = tool_codeorg(op="student_add", name="Bhai")
        self.assertIn("Bhai", out)

    def test_tool_codeorg_run_puzzle(self):
        out = tool_codeorg(op="run_puzzle", puzzle_id="a1-p1",
                           blocks_json='["move_forward","move_forward","move_forward"]')
        self.assertIn("correct", out)
        self.assertTrue("True" in out or "true" in out.lower())

    def test_tool_codeorg_unknown_op(self):
        out = tool_codeorg(op="bogus")
        self.assertIn("❌", out)


if __name__ == "__main__":
    unittest.main()
