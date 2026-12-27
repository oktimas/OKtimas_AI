"""MetaGPT integration tests."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import metagpt_integration as metagpt


class MetaGPTIntegrationTests(unittest.TestCase):
    def setUp(self):
        self._orig_available = metagpt._METAGPT_AVAILABLE

    def tearDown(self):
        metagpt._METAGPT_AVAILABLE = self._orig_available

    def test_not_available_by_default(self):
        metagpt._METAGPT_AVAILABLE = False
        self.assertFalse(metagpt.is_metagpt_available())

    def test_get_info_returns_dict(self):
        info = metagpt.metagpt_get_info()
        self.assertIsInstance(info, dict)
        self.assertEqual(info["name"], "MetaGPT")
        self.assertEqual(info["repo"], "https://github.com/FoundationAgents/MetaGPT")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("available", info)
        self.assertIn("capabilities", info)

    def test_create_software_company_none_when_unavailable(self):
        metagpt._METAGPT_AVAILABLE = False
        result = metagpt.create_software_company({})
        self.assertIsNone(result)

    def test_memory_add_search_works(self):
        result = metagpt.metagpt_memory_add("MetaGPT test memory entry")
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)

        results = metagpt.metagpt_memory_search("MetaGPT test")
        self.assertIsInstance(results, list)

    def test_capabilities_listed(self):
        info = metagpt.metagpt_get_info()
        caps = info["capabilities"]
        self.assertIn("is_metagpt_available", caps)
        self.assertIn("create_software_company", caps)
        self.assertIn("metagpt_memory_add", caps)
        self.assertIn("metagpt_memory_search", caps)


if __name__ == "__main__":
    unittest.main()