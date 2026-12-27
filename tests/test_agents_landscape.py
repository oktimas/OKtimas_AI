"""Agents Landscape layer tests — awesome-agents feature sources knowledge base."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import agents_landscape as al


class FrameworkTests(unittest.TestCase):
    def test_all_categories_live(self):
        r = al.frameworks()
        for cat in ("orchestration", "voice", "coding", "memory", "browser",
                    "computer-use"):
            self.assertIn(cat.upper(), r)

    def test_oktimas_marks(self):
        r = al.frameworks("orchestration")
        self.assertIn("brain/langgraph_workflow", r)
        self.assertIn("brain/crew_layer", r)

    def test_category_filter(self):
        r = al.frameworks("coding")
        self.assertIn("aider_layer", r)
        self.assertNotIn("crew_layer", r)

    def test_bad_category(self):
        self.assertIn("❌", al.frameworks("bogus"))


class SdkTests(unittest.TestCase):
    def test_sdk_catalog(self):
        r = al.sdks_list()
        for cat in ("llm", "voice", "tools", "vector", "eval"):
            self.assertIn(cat, r)


class GapTests(unittest.TestCase):
    def test_gap_analysis(self):
        r = al.gap_analysis()
        self.assertIn("Coverage:", r)
        self.assertIn("Urdu NLP", r)
        self.assertIn("Empire Kernel", r)


class TopTests(unittest.TestCase):
    def test_top_agents(self):
        r = al.top_agents()
        for name in ("Aider", "browser-use", "gpt-researcher", "LiveKit"):
            self.assertIn(name, r)


class DispatcherTests(unittest.TestCase):
    def test_routing(self):
        self.assertIsNone(al.handle_landscape_command("aos hire z"))
        self.assertIn("FRAMEWORK", al.handle_landscape_command(
            "landscape frameworks"))
        self.assertIn("SDK", al.handle_landscape_command("landscape sdks"))
        self.assertIn("GAP", al.handle_landscape_command("landscape gap"))
        self.assertIn("TOP", al.handle_landscape_command("landscape top"))
        self.assertIn("landscape commands",
                      al.handle_landscape_command("landscape bogus"))


if __name__ == "__main__":
    unittest.main()
