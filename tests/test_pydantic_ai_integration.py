"""Pydantic AI integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import pydantic_ai_integration as pa


class PydanticAIIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_pydantic_ai_get_info(self):
        info = pa.pydantic_ai_get_info()
        self.assertEqual(info["name"], "Pydantic AI")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("pydantic/pydantic-ai", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_pydantic_ai_memory_add_and_search(self):
        import time
        res = pa.pydantic_ai_memory_add(
            "Pydantic AI test entry " + str(time.time()),
            namespace="pai_test")
        self.assertIn("MEMORY", res)
        rows = pa.pydantic_ai_memory_search(
            "Pydantic AI", namespace="pai_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
