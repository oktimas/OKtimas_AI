"""Guardrails AI integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import guardrails_integration as gr


class GuardrailsIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_guardrails_get_info(self):
        info = gr.guardrails_get_info()
        self.assertEqual(info["name"], "Guardrails AI")
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertIn("guardrails-ai/guardrails", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_guardrails_memory_add_and_search(self):
        import time
        res = gr.guardrails_memory_add(
            "Guardrails AI test entry " + str(time.time()),
            namespace="gr_test")
        self.assertIn("MEMORY", res)
        rows = gr.guardrails_memory_search(
            "Guardrails AI", namespace="gr_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
