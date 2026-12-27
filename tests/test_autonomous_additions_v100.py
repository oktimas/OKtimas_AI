"""
Tests for OKTIMAS Autonomous Additions: Browser Pilot, Vector Vault, and Auto-Learner
"""
import os
import unittest
import tempfile
from unittest.mock import patch, MagicMock

from brain.vector_vault import store_memory, query_memory, memory_report
from brain.auto_learner_v100 import auto_learner_status, start_auto_learner, stop_auto_learner
from tools.browser_pilot import browser_navigate, browser_act


class TestAutonomousAdditions(unittest.TestCase):

    def test_vector_vault_crud(self):
        res = store_memory(
            topic="Test Neural Architecture",
            content="Transformer attention heads and multi-layer perceptron weights",
            category="architecture"
        )
        self.assertIn("VECTOR VAULT STORED", res)

        hits = query_memory("transformer attention", category="architecture")
        self.assertGreaterEqual(len(hits), 1)
        self.assertEqual(hits[0]["topic"], "Test Neural Architecture")

        rep = memory_report()
        self.assertIn("VECTOR BRAIN v100 STATUS", rep)
        self.assertIn("architecture", rep)

    def test_auto_learner_lifecycle(self):
        st = auto_learner_status()
        self.assertIn("Auto-Learner Status", st)

        with patch("threading.Thread") as mock_thread:
            start_res = start_auto_learner()
            self.assertIn("Background learning loop started", start_res)

        stop_res = stop_auto_learner()
        self.assertIn("Background learning stopped", stop_res)

    @patch("tools.browser_pilot._ensure_browser")
    def test_browser_pilot_validation(self, mock_browser):
        mock_b = MagicMock()
        mock_ctx = MagicMock()
        mock_page = MagicMock()
        mock_page.title.return_value = "Example Domain"
        mock_page.inner_text.return_value = "Illustrative examples for documentation."
        mock_ctx.new_page.return_value = mock_page
        mock_b.new_context.return_value = mock_ctx
        mock_browser.return_value = (mock_b, None)

        res = browser_navigate("https://example.com", headless=True)
        self.assertIn("Example Domain", res)
        self.assertIn("SCREENSHOT", res)


if __name__ == "__main__":
    unittest.main()
