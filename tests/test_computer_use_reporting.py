import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import unittest

from brain.computer_use import ComputerUse


class ComputerUseReportingTests(unittest.TestCase):
    def setUp(self):
        self.agent = ComputerUse.__new__(ComputerUse)

    def test_report_distinguishes_pixel_change_from_goal_verification(self):
        report = self.agent._agent_report(
            "open a page",
            [
                {
                    "step": 1,
                    "action": "click",
                    "result": "✅ clicked",
                    "screen_changed": True,
                },
                {
                    "step": 2,
                    "action": "done",
                    "result": "Page opened",
                },
            ],
            success_count=1,
            summary="Page opened",
        )

        self.assertIn("Agent assessment: Page opened", report)
        self.assertIn("Tool responses indicating success: 1/1", report)
        self.assertIn("Screen checks: 1/1 changed", report)
        self.assertIn("not proof the goal succeeded", report)
        self.assertIn("Goal completion was not independently verified.", report)

    def test_next_step_prompt_does_not_claim_pixel_change_verified_goal(self):
        prompt = self.agent._agent_prompt(
            "open a page",
            [
                {
                    "step": 1,
                    "action": "click",
                    "target": "browser",
                    "result": "✅ clicked",
                    "screen_changed": True,
                }
            ],
            step=2,
            max_steps=3,
        )

        self.assertIn("screen changed; goal not verified", prompt)
        self.assertNotIn("[verified ✅]", prompt)


if __name__ == "__main__":
    unittest.main()
