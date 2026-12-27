# -*- coding: utf-8 -*-
"""Task Board Stage-2 tests — goal->steps plan + remind guard (offline)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools import task_board as tb  # noqa: E402


class TaskPlanTests(unittest.TestCase):
    def setUp(self):
        fd, self.path = tempfile.mkstemp(prefix="tasks_", suffix=".json")
        os.close(fd)
        os.remove(self.path)
        self._old = tb._TASKS_FILE
        tb._TASKS_FILE = self.path

    def tearDown(self):
        tb._TASKS_FILE = self._old
        try:
            if os.path.exists(self.path):
                os.remove(self.path)
        except OSError:
            pass

    def test_plan_goal_template_fallback(self):
        # mind.plan LLM down/downroute -> honest template fallback
        from unittest.mock import patch
        with patch.dict(sys.modules, {"brain.mind": None}):
            p = tb.plan_goal("school project")
            self.assertTrue(p["ok"])
            self.assertEqual(p["source"], "template")
            self.assertTrue(len(p["milestones"]) >= 3)

    def test_plan_goal_mind_source(self):
        fake = {"ok": True, "milestones": [
            {"name": "M1", "steps": ["s1", "s2"], "success": "done"},
            {"name": "M2", "steps": ["s3"], "success": ""}]}
        from unittest.mock import patch
        with patch("brain.mind.plan", return_value=fake):
            p = tb.plan_goal("my goal")
            self.assertEqual(p["source"], "mind")
            self.assertEqual(len(p["milestones"]), 2)

    def test_plan_goal_empty(self):
        self.assertFalse(tb.plan_goal("  ")["ok"])
        self.assertFalse(tb.plan_goal(None)["ok"])

    def test_plan_is_suggestion_only(self):
        """plan_goal koi task create NAHI karta (suggestion-only rule)."""
        fake = {"ok": True, "milestones": [
            {"name": "M1", "steps": ["s1"], "success": ""}]}
        from unittest.mock import patch
        with patch("brain.mind.plan", return_value=fake):
            tb.plan_goal("goal x")
        self.assertEqual(tb.list_tasks()["tasks"], [])

    def test_plan_apply_creates_tasks(self):
        fake = {"ok": True, "milestones": [
            {"name": "M1", "steps": ["s1"], "success": ""},
            {"name": "M2", "steps": ["s2"], "success": ""}]}
        from unittest.mock import patch
        with patch("brain.mind.plan", return_value=fake):
            r = tb.plan_apply("goal y")
        self.assertTrue(r["ok"])
        self.assertEqual(r["count"], 2)
        tasks = tb.list_tasks()["tasks"]
        self.assertEqual(len(tasks), 2)
        self.assertEqual(tasks[0]["status"], "todo")
        self.assertEqual(tasks[0]["priority"], "medium")

    def test_command_plan_format(self):
        out = tb.task_board_command("task plan")
        self.assertIn("Format", out)
        out = tb.task_board_command("task plan | learn python")
        self.assertIn("Goal", out)

    def test_command_remind_blocked(self):
        out = tb.task_board_command("task remind | 9am alarm")
        self.assertIn("approval", out.lower())
        # koi external action nahi hua — sirf message
        self.assertEqual(tb.list_tasks()["tasks"], [])

    def test_plan_apply_empty(self):
        self.assertFalse(tb.plan_apply("")["ok"])


if __name__ == "__main__":
    unittest.main()
