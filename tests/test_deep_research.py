"""gpt-researcher pattern — deep research pipeline tests."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import deep_research as dr


class DeepResearchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.object(dr, "STATE_FILE",
                         str(Path(self.tmp.name) / "deepresearch.json"))
        p.start()
        self.addCleanup(p.stop)

    def test_plan_generates_questions_llm(self):
        class FakeLLM:
            @staticmethod
            def ask(prompt):
                return '["Q1 about topic", "Q2 about topic"]'

        with patch("brain.universal_llm.universal_llm",
                   create=True, new=FakeLLM):
            r = dr.generate_questions("nvidia stock")
        self.assertIn("PLANNER", r)
        self.assertIn("Q1 about topic", r)

    def test_plan_fallback_without_llm(self):
        with patch("brain.universal_llm.universal_llm", create=True) as m:
            m.ask = lambda p: "not json"
            r = dr.generate_questions("nvidia stock")
        self.assertIn("current state", r)   # template fallback

    def test_gather_collects_sources(self):
        dr.generate_questions("solar energy")

        class FakeTools:
            @staticmethod
            def run_tool(name, **kw):
                if name == "search_google":
                    return "results https://a.com/x https://b.com/y"
                if name == "wikipedia":
                    return "Solar energy is radiation from the sun."
                return "❌"

        with patch("brain.tool_registry.run_tool",
                   side_effect=FakeTools.run_tool), \
             patch("brain.universal_llm.universal_llm", create=True) as m:
            m.ask = lambda p: "Findings: solar is growing."
            r = dr.gather("solar energy")
        self.assertIn("EXECUTION", r)
        self.assertIn("enough sources", r)

    def test_publish_requires_gather(self):
        self.assertIn("gather karo", dr.publish("untouched topic"))

    def test_publish_deterministic_fallback(self):
        dr.generate_questions("wind energy")
        with patch("brain.tool_registry.run_tool",
                   side_effect=lambda name, **kw:
                       "https://a.com https://b.com https://c.com"
                       if name == "search_google" else "❌"), \
             patch("brain.universal_llm.universal_llm", create=True) as m:
            m.ask = lambda p: "Finding summary text."
            dr.gather("wind energy")
        with patch("brain.universal_llm.universal_llm", create=True) as m:
            m.ask = lambda p: ""   # publish LLM fail → deterministic
            r = dr.publish("wind energy")
        self.assertIn("RESEARCH REPORT", r)
        self.assertIn("FINDINGS", r)

    def test_dispatcher(self):
        self.assertIsNone(dr.handle_research_pipeline("aos hire q"))
        self.assertIn("deepresearch commands",
                      dr.handle_research_pipeline("deepresearch bogus"))


if __name__ == "__main__":
    unittest.main()
