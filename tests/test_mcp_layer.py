"""MCP Python SDK layer tests — context, resources, tools, sessions."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import mcp_layer as mcp


class McpCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        self._saved = {k: os.environ.get(k) for k in ()}
        self.addCleanup(mcp._save, mcp._load())

    def _restore(self):
        pass

    def _reset(self):
        mcp._save({"context": [], "resources": {}, "tools": {}, "sessions": {}, "memory": []})


class ContextTests(McpCase):
    def test_add_and_show(self):
        self._reset()
        out = mcp.context_add("user", "hello")
        self.assertIn("+1", out)
        out = mcp.context_show()
        self.assertIn("hello", out)

    def test_clear(self):
        self._reset()
        mcp.context_add("user", "a")
        mcp.context_add("assistant", "b")
        out = mcp.context_clear()
        self.assertIn("Cleared", out)


class ResourceTests(McpCase):
    def test_add_and_list(self):
        self._reset()
        out = mcp.resource_add("myfile", "/path/to/file")
        self.assertIn("registered", out)
        out = mcp.resources_list()
        self.assertIn("myfile", out)

    def test_remove(self):
        self._reset()
        mcp.resource_add("x", "y")
        out = mcp.resource_remove("x")
        self.assertIn("removed", out)


class ToolTests(McpCase):
    def test_add_and_list(self):
        self._reset()
        out = mcp.tool_add("fetch", "Fetch a page", "{\"url\": \"string\"}")
        self.assertIn("registered", out)
        out = mcp.tools_list()
        self.assertIn("fetch", out)

    def test_remove(self):
        self._reset()
        mcp.tool_add("x", "d", "a")
        out = mcp.tool_remove("x")
        self.assertIn("removed", out)


class SessionTests(McpCase):
    def test_start_and_message(self):
        self._reset()
        out = mcp.session_start("s1")
        self.assertIn("started", out)
        out = mcp.session_add_message("s1", "user", "hi")
        self.assertIn("added", out)


class FullIntegrationTests(McpCase):
    def test_full_flow(self):
        self._reset()
        mcp.context_add("user", "what is the capital")
        mcp.resource_add("wiki", "https://example.com")
        mcp.tool_add("search", "Search wiki", "{\"query\": \"string\"}")
        out = mcp.session_start("s1")
        out = mcp.session_add_message("s1", "user", "test")
        self.assertTrue(True)  # just ensure no crash


if __name__ == "__main__":
    unittest.main()