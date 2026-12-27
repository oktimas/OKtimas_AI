"""LlamaIndex integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import llamaindex_integration as li


class LlamaIndexIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_llamaindex_get_info(self):
        info = li.llamaindex_get_info()
        self.assertEqual(info["name"], "LlamaIndex")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("run-llama/llama_index", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_llamaindex_memory_add_and_search(self):
        import time
        res = li.llamaindex_memory_add(
            "LlamaIndex test entry " + str(time.time()),
            namespace="li_test")
        self.assertIn("MEMORY", res)
        rows = li.llamaindex_memory_search(
            "LlamaIndex", namespace="li_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
