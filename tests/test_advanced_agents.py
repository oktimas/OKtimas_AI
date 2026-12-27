"""Advanced agents layer tests — Storm/DeepDive/Composio/OpenAI-agents."""
import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import advanced_agents as aa


class StormTests(unittest.TestCase):
    def setUp(self):
        # deterministic — LLM unavailable simulate
        self.p1 = patch.object(aa, "_llm_question", return_value=None)
        self.p2 = patch.object(aa, "_llm_answer", return_value=None)
        self.p1.start()
        self.p2.start()
        self.addCleanup(self.p1.stop)
        self.addCleanup(self.p2.stop)

    def test_all_four_perspectives(self):
        r = aa.storm("EV battery recycling")
        for persona in ("Optimist", "Skeptic", "Historian", "Pragmatist"):
            self.assertIn(persona, r)
        self.assertIn("deepresearch gather", r)

    def test_fallback_without_llm(self):
        r = aa.storm("fusion power")
        self.assertIn("STORM", r)
        self.assertIn("verify", r)

    def test_requires_topic(self):
        self.assertIn("❌", aa.storm("ab"))


class DeepDiveTests(unittest.TestCase):
    def setUp(self):
        # deterministic — LLM unavailable simulate (fallback path)
        self.p1 = patch.object(aa, "_llm_question", return_value=None)
        self.p2 = patch.object(aa, "_llm_answer", return_value=None)
        self.p1.start()
        self.p2.start()
        self.addCleanup(self.p1.stop)
        self.addCleanup(self.p2.stop)

    def test_rounds_execute(self):
        r = aa.deepdive("quantum computing", rounds=2)
        self.assertIn("Round 1", r)
        self.assertIn("Round 2", r)
        self.assertIn("truth check", r)

    def test_clamped_rounds(self):
        r = aa.deepdive("quantum computing big", rounds=99)
        self.assertNotIn("Round 4", r)   # max 3

    def test_requires_topic(self):
        self.assertIn("❌", aa.deepdive("x"))


class ToolsHubTests(unittest.TestCase):
    def test_full_catalog(self):
        r = aa.tools_list()
        self.assertIn("github", r)
        self.assertIn("notion", r)

    def test_filtered(self):
        r = aa.tools_list("issue")
        self.assertIn("issue_create", r)
        self.assertNotIn("page_create", r)

    def test_no_match(self):
        self.assertIn("❌", aa.tools_list("nonexistent_tool_xyz"))


class RegistryTests(unittest.TestCase):
    def test_registry_lists_guardrails(self):
        r = aa.agents_registry()
        for agent in ("researcher", "coder", "browser", "analyst"):
            self.assertIn(agent, r)
        self.assertIn("guardrail", r)


class DispatcherTests(unittest.TestCase):
    def test_routing(self):
        self.assertIsNone(aa.handle_advanced_command("aos hire q"))
        self.assertIn("STORM", aa.handle_advanced_command("storm solar farms"))
        self.assertIn("TOOL HUB", aa.handle_advanced_command("tools"))
        self.assertIn("REGISTRY", aa.handle_advanced_command("agents"))
