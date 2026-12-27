"""Awesome LangChain integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import awesome_langchain_integration as aw


class AwesomeLangChainIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_awesome_langchain_get_info(self):
        info = aw.awesome_langchain_get_info()
        self.assertEqual(info["name"], "Awesome LangChain")
        self.assertEqual(info["license"], "CC0-1.0")
        self.assertIn("kyrolabs/awesome-langchain", info["repo"])

    def test_list_langchain_resources(self):
        res = aw.list_langchain_resources()
        self.assertIsInstance(res, list)
        self.assertTrue(len(res) > 0)

    def test_awesome_langchain_memory_add_and_search(self):
        import time
        res = aw.awesome_langchain_memory_add(
            "Awesome LangChain test " + str(time.time()),
            namespace="awl_test")
        self.assertIn("MEMORY", res)
        rows = aw.awesome_langchain_memory_search(
            "Awesome", namespace="awl_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
