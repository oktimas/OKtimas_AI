"""MCP Servers layer tests — list + invoke."""
import os
import sys
import json
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import mcp_servers_layer as mcp


class McpServersCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        self._saved = {k: os.environ.get(k) for k in ()}
        self.addCleanup(mcp._save, mcp._load)

    def _restore(self):
        pass

    def _reset(self):
        mcp._save({"servers": {}, "history": []})


class ListTests(McpServersCase):
    def test_list_servers(self):
        self._reset()
        out = mcp.list_servers()
        self.assertIn("datetime", out)
        self.assertIn("reverse", out)


class InvokeTests(McpServersCase):
    def test_invoke_datetime(self):
        self._reset()
        out = mcp.invoke_server("datetime")
        self.assertIn("✅", out) or self.assertIn("result", out)

    def test_invoke_unknown(self):
        self._reset()
        out = mcp.invoke_server("ghost")
        self.assertIn("nahi mila", out)


if __name__ == "__main__":
    unittest.main()