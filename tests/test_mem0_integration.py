"""Mem0 integration tests."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import mem0_integration as mem0


class Mem0IntegrationTests(unittest.TestCase):
    def setUp(self):
        self._orig_available = mem0._MEM0_AVAILABLE

    def tearDown(self):
        mem0._MEM0_AVAILABLE = self._orig_available

    def test_not_available_by_default(self):
        mem0._MEM0_AVAILABLE = False
        self.assertFalse(mem0.is_mem0_available())

    def test_get_info_returns_dict(self):
        info = mem0.mem0_get_info()
        self.assertIsInstance(info, dict)
        self.assertEqual(info["name"], "Mem0")
        self.assertEqual(info["repo"], "https://github.com/mem0ai/mem0")
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertIn("available", info)
        self.assertIn("capabilities", info)

    def test_create_config_none_when_unavailable(self):
        mem0._MEM0_AVAILABLE = False
        result = mem0.create_mem0_config("user1")
        self.assertIsNone(result)

    def test_memory_add_search_works(self):
        result = mem0.mem0_memory_add("Mem0 test memory entry")
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)

        results = mem0.mem0_memory_search("Mem0 test")
        self.assertIsInstance(results, list)

    def test_capabilities_listed(self):
        info = mem0.mem0_get_info()
        caps = info["capabilities"]
        self.assertIn("is_mem0_available", caps)
        self.assertIn("create_mem0_config", caps)
        self.assertIn("mem0_memory_add", caps)
        self.assertIn("mem0_memory_search", caps)


if __name__ == "__main__":
    unittest.main()
