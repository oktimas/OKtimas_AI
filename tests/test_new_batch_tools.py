import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import unittest

from brain.tool_registry import TOOLS, run_tool
from tools.code_interpreter import run_code_interpreter
from tools.social_autopilot import run_social_autopilot

class TestNewProductionTools(unittest.TestCase):
    def test_registrations(self):
        self.assertIn("code_interpreter", TOOLS)
        self.assertIn("social_autopilot", TOOLS)
        self.assertIn("email_send", TOOLS)

    def test_code_interpreter_execution(self):
        res = run_code_interpreter("print('OKTIMAS_ONLINE_2026')")
        self.assertEqual(res.get("status"), "success")
        self.assertEqual(res.get("exit_code"), 0)
        self.assertIn("OKTIMAS_ONLINE_2026", res.get("stdout"))

    def test_code_interpreter_timeout(self):
        # Timeout handling
        res = run_code_interpreter("import time; time.sleep(5)", timeout=1)
        self.assertEqual(res.get("status"), "timeout")

    def test_social_autopilot_queue(self):
        res = run_social_autopilot(action="schedule", platform="linkedin", content="OKTIMAS AI Autonomous Update")
        self.assertEqual(res.get("status"), "success")
        self.assertIn("post", res)

        listing = run_social_autopilot(action="list", platform="linkedin")
        self.assertEqual(listing.get("status"), "success")
        self.assertTrue(len(listing.get("posts")) > 0)

if __name__ == "__main__":
    unittest.main()
