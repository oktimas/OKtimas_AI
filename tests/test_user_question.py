import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import unittest
from unittest.mock import Mock

from brain.user_question import ask_user_question, request_handler
from brain.approval_system import ApprovalSystem
from brain.tool_certificates import certificate


class UserQuestionTests(unittest.TestCase):
    def test_question_requires_two_to_four_distinct_options(self):
        self.assertIn("2 se 4", ask_user_question("Pick one", ["Only one"]))
        self.assertIn(
            "unique",
            ask_user_question("Pick one", ["Same", {"label": "same", "description": "again"}]),
        )

    def test_question_rejects_invalid_option_content(self):
        self.assertIn("label/description", ask_user_question("Pick", ["A", 42]))
        self.assertIn("characters", ask_user_question("Pick", ["x" * 101, "B"]))
        self.assertIn("1-1000", ask_user_question("", ["A", "B"]))

    def test_dashboard_handler_receives_clean_structured_options(self):
        handler = Mock(return_value="compact")
        options = ["compact", {"label": "detailed", "description": "More detail"}]

        with request_handler(handler):
            answer = ask_user_question("Which format?", options)

        self.assertEqual(answer, "compact")
        handler.assert_called_once_with(
            "Which format?",
            [
                {"label": "compact", "description": ""},
                {"label": "detailed", "description": "More detail"},
            ],
        )

    def test_question_without_dashboard_handler_fails_explicitly(self):
        result = ask_user_question("Which format?", ["compact", "detailed"])
        self.assertIn("local Oktimas dashboard", result)

    def test_clarification_is_non_risky_and_does_not_require_action_approval(self):
        approvals = ApprovalSystem()
        self.assertFalse(approvals.needs_approval("ask_user_question"))
        self.assertEqual(certificate("ask_user_question")["min_level"], 0)


if __name__ == "__main__":
    unittest.main()
