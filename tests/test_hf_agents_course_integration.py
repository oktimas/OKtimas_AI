"""Hugging Face Agents Course integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import hf_agents_course_integration as hfc


class HFAgentsCourseIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_hf_agents_course_get_info(self):
        info = hfc.hf_agents_course_get_info()
        self.assertEqual(info["name"], "Hugging Face Agents Course")
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertIn("huggingface/agents-course", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_hf_agents_course_memory_add_and_search(self):
        import time
        res = hfc.hf_agents_course_memory_add(
            "HF Agents Course test entry " + str(time.time()),
            namespace="hfc_test")
        self.assertIn("MEMORY", res)
        rows = hfc.hf_agents_course_memory_search(
            "HF Agents Course", namespace="hfc_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
