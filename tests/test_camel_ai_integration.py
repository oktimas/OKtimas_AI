"""CAMEL-AI integration tests."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import camel_ai_integration as camel


class CAMELAIIntegrationTests(unittest.TestCase):
    def setUp(self):
        self._orig_available = camel._CAMEL_AI_AVAILABLE

    def tearDown(self):
        camel._CAMEL_AI_AVAILABLE = self._orig_available

    def test_not_available_by_default(self):
        camel._CAMEL_AI_AVAILABLE = False
        self.assertFalse(camel.is_camel_ai_available())

    def test_get_info_returns_dict(self):
        info = camel.camel_ai_get_info()
        self.assertIsInstance(info, dict)
        self.assertEqual(info["name"], "CAMEL-AI")
        self.assertEqual(info["repo"], "https://github.com/camel-ai/camel")
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertIn("available", info)
        self.assertIn("capabilities", info)

    def test_memory_add_search_works(self):
        result = camel.camel_ai_memory_add("CAMEL-AI test memory entry")
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)

        results = camel.camel_ai_memory_search("CAMEL-AI test")
        self.assertIsInstance(results, list)

    def test_capabilities_listed(self):
        info = camel.camel_ai_get_info()
        caps = info["capabilities"]
        self.assertIn("is_camel_ai_available", caps)
        self.assertIn("camel_ai_memory_add", caps)
        self.assertIn("camel_ai_memory_search", caps)


if __name__ == "__main__":
    unittest.main()