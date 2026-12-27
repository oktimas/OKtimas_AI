import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import json
import os
import tempfile
import unittest
from unittest.mock import patch

from tools import task_board


class TaskBoardTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path_patch = patch(
            "tools.task_board._TASKS_FILE",
            os.path.join(self.temp_dir.name, "tasks.json"),
        )
        self.path_patch.start()
        self.addCleanup(self.path_patch.stop)
        self.addCleanup(self.temp_dir.cleanup)

    def test_add_list_and_update_task_persistently(self):
        created = task_board.add_task(
            "Review invoice", "Check the latest bill", "high", "2026-12-01",
        )
        self.assertTrue(created["ok"])
        task = created["task"]
        self.assertEqual(task["status"], "todo")
        self.assertEqual(task["priority"], "high")
        self.assertEqual(task["due_date"], "2026-12-01")

        listed = task_board.list_tasks()
        self.assertEqual(listed["tasks"], [task])
        updated = task_board.update_task(task["id"], status="in_progress")
        self.assertTrue(updated["ok"])
        self.assertEqual(task_board.list_tasks("in_progress")["tasks"][0]["id"], task["id"])

        with open(task_board._TASKS_FILE, encoding="utf-8") as file:
            self.assertEqual(json.load(file)[0]["status"], "in_progress")

    def test_add_rejects_invalid_fields_without_writing(self):
        invalid = [
            {"title": ""},
            {"title": "Task", "priority": "critical"},
            {"title": "Task", "due_date": "tomorrow"},
            {"title": "Task", "due_date": "20261201"},
            {"title": "Task", "due_date": "2026-02-30"},
            {"title": "Task", "description": "x" * 2001},
        ]
        for values in invalid:
            with self.subTest(values=values):
                self.assertFalse(task_board.add_task(**values)["ok"])
        self.assertFalse(os.path.exists(task_board._TASKS_FILE))

    def test_update_rejects_invalid_or_missing_tasks(self):
        self.assertFalse(task_board.update_task("../escape", status="done")["ok"])
        self.assertFalse(task_board.update_task("a" * 12, status="done")["ok"])
        self.assertFalse(task_board.update_task("a" * 12, status="delete")["ok"])

    def test_storage_failure_is_returned_to_caller(self):
        with patch("tools.task_board._save", side_effect=OSError("disk unavailable")):
            result = task_board.add_task("Save this task")
        self.assertFalse(result["ok"])
        self.assertIn("disk unavailable", result["error"])

    def test_task_board_command_routes_add_list_and_status(self):
        created = task_board.task_board_command(
            "task add | Write report | Review notes | medium | 2026-11-01"
        )
        self.assertIn("Task add ho gaya", created)
        task_id = created.rsplit(" ", 1)[-1].rstrip(")")
        listed = task_board.task_board_command("task board")
        self.assertIn("Write report", listed)
        changed = task_board.task_board_command(
            f"task status | {task_id} | done"
        )
        self.assertIn("status: done", changed)


if __name__ == "__main__":
    unittest.main()
