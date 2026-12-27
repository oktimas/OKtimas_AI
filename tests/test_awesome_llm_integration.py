"""Awesome LLM integration tests."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import awesome_llm_integration as awesome


class AwesomeLLMIntegrationTests(unittest.TestCase):
    def setUp(self):
        self._orig_available = awesome._AWESOME_LLM_AVAILABLE

    def tearDown(self):
        awesome._AWESOME_LLM_AVAILABLE = self._orig_available

    def test_get_info_returns_dict(self):
        info = awesome.awesome_llm_get_info()
        self.assertIsInstance(info, dict)
        self.assertEqual(info["name"], "Awesome LLM")
        self.assertEqual(info["repo"], "https://github.com/Hannibal046/Awesome-LLM")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("available", info)
        self.assertIn("capabilities", info)

    def test_awesome_llm_get_resources(self):
        result = awesome.awesome_llm_get_resources()
        self.assertIsInstance(result, dict)
        self.assertTrue(result.get("all_available", False))

    def test_awesome_llm_search(self):
        results = awesome.awesome_llm_search("LangChain")
        self.assertIsInstance(results, list)
        # Results may be empty if the resources file doesn't have exact matches

    def test_capabilities_listed(self):
        info = awesome.awesome_llm_get_info()
        caps = info["capabilities"]
        self.assertIn("is_awesome_llm_available", caps)
        self.assertIn("awesome_llm_get_resources", caps)
        self.assertIn("awesome_llm_search", caps)


if __name__ == "__main__":
    unittest.main()