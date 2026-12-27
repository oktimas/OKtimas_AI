# File: tests/test_vendor_langgraph.py
"""Tests for the vendored LangGraph integration layer (Repo #1)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import vendor_langgraph_layer as vl


class VendorLangGraphTests(unittest.TestCase):
    def test_module_imports(self):
        self.assertTrue(hasattr(vl, "is_langgraph_available"))

    def test_status_string(self):
        status = vl.get_langgraph_status()
        self.assertTrue(status.startswith(("🟢", "⚪")))

    def test_run_simple_agent(self):
        if vl.is_langgraph_available():
            out = vl.run_simple_agent("hello")
            self.assertEqual(out["status"], "success")
            self.assertIn("oktimas-graph", out["result"]["output"])
        else:
            out = vl.run_simple_agent("hello")
            self.assertEqual(out["status"], "unavailable")


if __name__ == "__main__":
    unittest.main()
