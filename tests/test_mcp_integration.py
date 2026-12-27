"""MCP integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import mcp_integration as mcp_mod


class MCPIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_mcp_get_info(self):
        info = mcp_mod.mcp_get_info()
        self.assertEqual(info["name"], "MCP")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("awslabs/mcp", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_mcp_memory_add_and_search(self):
        import time
        res = mcp_mod.mcp_memory_add(
            "MCP test entry " + str(time.time()),
            namespace="mcp_test")
        self.assertIn("MEMORY", res)
        rows = mcp_mod.mcp_memory_search(
            "MCP", namespace="mcp_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
