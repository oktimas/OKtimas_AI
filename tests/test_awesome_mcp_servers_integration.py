"""Awesome MCP Servers integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import awesome_mcp_servers_integration as aw


class AwesomeMCPServersIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_awesome_mcp_servers_get_info(self):
        info = aw.awesome_mcp_servers_get_info()
        self.assertEqual(info["name"], "Awesome MCP Servers")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("punkpeye/awesome-mcp-servers", info["repo"])

    def test_list_mcp_servers(self):
        servers = aw.list_mcp_servers()
        self.assertIsInstance(servers, list)
        self.assertTrue(len(servers) > 0)

    def test_awesome_mcp_servers_memory_add_and_search(self):
        import time
        res = aw.awesome_mcp_servers_memory_add(
            "Awesome MCP test " + str(time.time()),
            namespace="awm_test")
        self.assertIn("MEMORY", res)
        rows = aw.awesome_mcp_servers_memory_search(
            "Awesome", namespace="awm_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
