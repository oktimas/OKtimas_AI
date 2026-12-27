"""Tests for RAGFlow integration."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import ragflow_integration as ragflow


class RagflowIntegrationTests(unittest.TestCase):
    def setUp(self):
        self._orig_available = ragflow._RAGFLOW_AVAILABLE

    def tearDown(self):
        ragflow._RAGFLOW_AVAILABLE = self._orig_available

    def test_not_available_by_default(self):
        ragflow._RAGFLOW_AVAILABLE = False
        self.assertFalse(ragflow.is_ragflow_available())

    def test_get_info_returns_dict(self):
        info = ragflow.ragflow_get_info()
        self.assertIsInstance(info, dict)
        self.assertEqual(info["name"], "RAGFlow")
        self.assertEqual(info["repo"], "https://github.com/infiniflow/ragflow")
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertIn("available", info)
        self.assertIn("capabilities", info)

    def test_create_session_none_when_unavailable(self):
        ragflow._RAGFLOW_AVAILABLE = False
        result = ragflow.create_ragflow_session("user1")
        self.assertIsNone(result)

    def test_memory_add_search_works(self):
        result = ragflow.ragflow_memory_add("RAGFlow test memory entry")
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)

        results = ragflow.ragflow_memory_search("RAGFlow test")
        self.assertIsInstance(results, list)

    def test_capabilities_listed(self):
        info = ragflow.ragflow_get_info()
        caps = info["capabilities"]
        self.assertIn("is_ragflow_available", caps)
        self.assertIn("create_ragflow_session", caps)
        self.assertIn("ragflow_memory_add", caps)
        self.assertIn("ragflow_memory_search", caps)


if __name__ == "__main__":
    unittest.main()