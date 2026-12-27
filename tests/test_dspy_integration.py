"""DSPy integration tests."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import dspy_integration as dspy


class DSPyIntegrationTests(unittest.TestCase):
    def setUp(self):
        self._orig_available = dspy._DSPY_AVAILABLE

    def tearDown(self):
        dspy._DSPY_AVAILABLE = self._orig_available

    def test_not_available_by_default(self):
        dspy._DSPY_AVAILABLE = False
        self.assertFalse(dspy.is_dspy_available())

    def test_get_info_returns_dict(self):
        info = dspy.dspy_get_info()
        self.assertIsInstance(info, dict)
        self.assertEqual(info["name"], "DSPy")
        self.assertEqual(info["repo"], "https://github.com/stanfordnlp/dspy")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("available", info)
        self.assertIn("capabilities", info)

    def test_memory_add_search_works(self):
        result = dspy.dspy_memory_add("DSPy test memory entry")
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)

        results = dspy.dspy_memory_search("DSPy test")
        self.assertIsInstance(results, list)

    def test_capabilities_listed(self):
        info = dspy.dspy_get_info()
        caps = info["capabilities"]
        self.assertIn("is_dspy_available", caps)
        self.assertIn("dspy_memory_add", caps)
        self.assertIn("dspy_memory_search", caps)


if __name__ == "__main__":
    unittest.main()