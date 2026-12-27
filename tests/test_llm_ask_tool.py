"""LLM Ask tool tests — mocked, no network."""
import json
import sys
import unittest
from unittest.mock import patch

import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import llm_ask_tool as L


class LLMAskTests(unittest.TestCase):
    def test_usage_and_check(self):
        with patch("brain.universal_llm.universal_llm.health_report",
                   return_value={"groq": "healthy"}):
            out = L.tool_llm_ask("check")
        self.assertIn("LLM ASK", out)

    def test_ask(self):
        with patch("brain.universal_llm.universal_llm.ask",
                   return_value="OK") as m:
            out = json.loads(L.tool_llm_ask("ask", "Reply OK"))
        self.assertTrue(out["ok"])
        self.assertEqual(out["answer"], "OK")
        m.assert_called_once_with("Reply OK")

    def test_all_ops(self):
        for op, method in (("private", "ask_private"), ("routed", "ask_routed"),
                           ("verify", "independent_verify"), ("route", "route_for")):
            with self.subTest(op=op):
                with patch("brain.universal_llm.universal_llm." + method,
                           return_value="result"):
                    out = json.loads(L.tool_llm_ask(op, "hello"))
                self.assertTrue(out["ok"])
                self.assertEqual(out["op"], op)

    def test_empty_prompt(self):
        self.assertIn("❌", L.tool_llm_ask("ask", ""))

    def test_error_safe(self):
        with patch("brain.universal_llm.universal_llm.ask",
                   side_effect=RuntimeError("boom")):
            out = L.tool_llm_ask("ask", "x")
        self.assertIn("❌", out)
        self.assertIn("boom", out)

    def test_dispatch(self):
        self.assertIsNone(L.handle_llm_ask_command("other"))
        with patch("brain.universal_llm.universal_llm.health_report",
                   return_value={}):
            self.assertIn("LLM ASK", L.handle_llm_ask_command("llm_ask check"))


if __name__ == "__main__":
    unittest.main()
