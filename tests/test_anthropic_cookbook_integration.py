"""Anthropic Cookbook integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import anthropic_cookbook_integration as ac


class AnthropicCookbookIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_anthropic_cookbook_get_info(self):
        info = ac.anthropic_cookbook_get_info()
        self.assertEqual(info["name"], "Anthropic Cookbook")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("anthropics/claude-cookbooks", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_anthropic_cookbook_memory_add_and_search(self):
        import time
        res = ac.anthropic_cookbook_memory_add(
            "Anthropic Cookbook test entry " + str(time.time()),
            namespace="ac_test")
        self.assertIn("MEMORY", res)
        rows = ac.anthropic_cookbook_memory_search(
            "Anthropic Cookbook", namespace="ac_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
