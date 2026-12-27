import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import json
import os
import tempfile
import unittest
from unittest.mock import patch

from tools import dashboard_quick_actions as quick_actions


class DashboardQuickActionStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.file_patch = patch(
            "tools.dashboard_quick_actions._ACTIONS_FILE",
            os.path.join(self.temp_dir.name, "quick_actions.json"),
        )
        self.file_patch.start()
        self.addCleanup(self.file_patch.stop)
        self.addCleanup(self.temp_dir.cleanup)

    def test_actions_add_list_remove_and_persist(self):
        added = quick_actions.add_action("Daily status", "backend status")
        self.assertTrue(added["ok"])
        action = added["action"]
        self.assertEqual(quick_actions.list_actions()["actions"], [action])
        with open(quick_actions._ACTIONS_FILE, encoding="utf-8") as file:
            self.assertEqual(json.load(file), [action])

        self.assertTrue(quick_actions.remove_action(action["id"])["ok"])
        self.assertEqual(quick_actions.list_actions()["actions"], [])
        self.assertFalse(quick_actions.remove_action(action["id"])["ok"])

    def test_add_validates_fields_and_enforces_limit(self):
        self.assertFalse(quick_actions.add_action("", "command")["ok"])
        self.assertFalse(quick_actions.add_action("x" * 41, "command")["ok"])
        self.assertFalse(quick_actions.add_action("label", "")["ok"])
        self.assertFalse(quick_actions.add_action("label", "x" * 301)["ok"])

        for index in range(12):
            self.assertTrue(
                quick_actions.add_action(f"Action {index}", f"command {index}")["ok"]
            )
        self.assertFalse(quick_actions.add_action("Overflow", "command")["ok"])
        self.assertEqual(len(quick_actions.list_actions()["actions"]), 12)

    def test_storage_failure_is_reported(self):
        with patch(
            "tools.dashboard_quick_actions._save",
            side_effect=OSError("disk unavailable"),
        ):
            result = quick_actions.add_action("Action", "command")
        self.assertFalse(result["ok"])
        self.assertIn("disk unavailable", result["error"])

    def test_legacy_actions_import_once_with_validation(self):
        result = quick_actions.import_legacy_actions([
            {"label": "Status", "command": "backend status"},
        ])
        self.assertTrue(result["ok"])
        self.assertTrue(result["imported"])
        self.assertEqual(result["actions"][0]["label"], "Status")
        self.assertFalse(quick_actions.import_legacy_actions([
            {"label": "Status", "command": "backend status"},
        ])["imported"])
        merged = quick_actions.import_legacy_actions([
            {"label": "Tasks", "command": "backend tasks"},
        ])
        self.assertTrue(merged["imported"])
        self.assertEqual(len(merged["actions"]), 2)
        self.assertFalse(quick_actions.import_legacy_actions([
            {"label": "Bad", "command": "x" * 301},
        ])["ok"])


if __name__ == "__main__":
    unittest.main()
