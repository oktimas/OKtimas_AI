"""MCP Python SDK integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import mcp_python_sdk_integration as mcp_sdk


class MCPPythonSDKIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_mcp_python_sdk_get_info(self):
        info = mcp_sdk.mcp_python_sdk_get_info()
        self.assertEqual(info["name"], "MCP Python SDK")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("modelcontextprotocol/python-sdk", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_mcp_python_sdk_memory_add_and_search(self):
        import time
        res = mcp_sdk.mcp_python_sdk_memory_add(
            "MCP Python SDK test entry " + str(time.time()),
            namespace="mcp_sdk_test")
        self.assertIn("MEMORY", res)
        rows = mcp_sdk.mcp_python_sdk_memory_search(
            "MCP Python SDK", namespace="mcp_sdk_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
