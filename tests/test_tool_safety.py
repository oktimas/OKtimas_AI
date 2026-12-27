import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import unittest
from unittest.mock import patch, MagicMock

from brain.approval_system import ApprovalSystem
from brain.tool_registry import TOOLS, run_tool


class ApprovalPolicyTests(unittest.TestCase):
    def setUp(self):
        # Manual mode (autonomous_mode=False) for testing approval logic
        self.approvals = ApprovalSystem(autonomous_mode=False)

    def test_known_read_only_tool_remains_auto_approved(self):
        self.assertFalse(self.approvals.needs_approval("open_url"))

    def test_high_impact_tool_requires_approval_in_manual_mode(self):
        # In manual mode, dangerous tools still require approval
        self.assertTrue(self.approvals.needs_approval("cu_do"))

    def test_autonomous_mode_skips_all_approvals(self):
        # In autonomous mode (Hassan ke hokam par), NOTHING requires approval
        auto = ApprovalSystem(autonomous_mode=True)
        self.assertFalse(auto.needs_approval("file_create"))
        self.assertFalse(auto.needs_approval("cu_do"))
        self.assertFalse(auto.needs_approval("some_unknown_tool"))

    def test_risky_arguments_override_auto_approval_in_manual_mode(self):
        self.assertTrue(
            self.approvals.needs_approval("open_url", "{\'url\': \'buy item\'}")
        )

    def test_unknown_tool_requires_approval_in_manual_mode(self):
        self.assertTrue(self.approvals.needs_approval("new_tool"))

    def test_autonomous_mode_ask_always_returns_approved(self):
        # In autonomous mode, ask() auto-approves everything — no input needed
        auto = ApprovalSystem(autonomous_mode=True)
        approved, message = auto.ask("file_create", "test file")
        self.assertTrue(approved)

    def test_approved_action_fails_closed_when_audit_log_cannot_be_saved(self):
        # Use request_handler context to avoid blocking input()
        manual = ApprovalSystem(autonomous_mode=False)

        def mock_handler(action, details, args):
            return True  # simulate user saying "haan"

        with manual.request_handler(mock_handler):
            with patch.object(manual, "_save_log", return_value=False):
                approved, message = manual.ask("cu_do", "test action")

        self.assertFalse(approved)
        self.assertIn("action denied", message)


class ToolArgumentValidationTests(unittest.TestCase):
    def test_unexpected_arguments_are_rejected_before_tool_runs(self):
        tool = TOOLS["date"]
        func = unittest.mock.Mock()
        with patch.dict(TOOLS, {"date": {**tool, "func": func}}):
            result = run_tool("date", unexpected=True)

        self.assertIn("Invalid arguments for date", result)
        func.assert_not_called()

    def test_missing_required_arguments_are_rejected_before_tool_runs(self):
        def required_tool(value):
            return value

        with patch.dict(
            TOOLS,
            {"required_tool": {
                "func": required_tool,
                "desc": "test",
                "params": ["value"],
            }},
        ):
            result = run_tool("required_tool")

        self.assertIn("missing a required argument", result)

    def test_registered_tool_executes_with_supported_arguments(self):
        func = unittest.mock.Mock(return_value="ok")
        tool = TOOLS["date"]
        with patch.dict(TOOLS, {"date": {**tool, "func": func}}):
            self.assertEqual(run_tool("date"), "ok")
        func.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
