"""Prompt Packs layer tests — awesome-prompts/awesome-copilot patterns."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import prompt_packs as pp


class PromptTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.object(pp, "STATE_FILE",
                         str(Path(self.tmp.name) / "prompts.json"))
        p.start()
        self.addCleanup(p.stop)

    def test_starter_catalog_loaded(self):
        s = pp._load()
        self.assertGreaterEqual(len(s["prompts"]), 12)
        cats = {p["category"] for p in s["prompts"]}
        self.assertIn("coding", cats)
        self.assertIn("research", cats)

    def test_list_filter_by_category(self):
        r = pp.prompt_list("coding")
        self.assertIn("senior-dev", r)
        self.assertNotIn("fact-checker", r)

    def test_list_bad_category(self):
        r = pp.prompt_list("nonexistent")
        self.assertIn("❌", r)

    def test_search(self):
        r = pp.prompt_search("debug")
        self.assertIn("debug-master", r)

    def test_search_short_rejected(self):
        self.assertIn("❌", pp.prompt_search("d"))

    def test_show(self):
        r = pp.prompt_show("fact-checker")
        self.assertIn("supported/contradicted", r)

    def test_show_missing(self):
        self.assertIn("❌", pp.prompt_show("ghost-id"))

    def test_add_custom(self):
        r = pp.prompt_add("My Prompt | testing | custom text here")
        self.assertIn("✅", r)
        s = pp._load()
        self.assertEqual(s["custom_added"], 1)
        r = pp.prompt_show("my-prompt")
        self.assertIn("custom text here", r)

    def test_add_duplicate_rejected(self):
        pp.prompt_add("Test A | x | y")
        r = pp.prompt_add("Test A | x | y2")
        self.assertIn("❌", r)

    def test_add_validation(self):
        self.assertIn("❌", pp.prompt_add("only-name"))
        self.assertIn("❌", pp.prompt_add("name | cat | "))


class DispatcherTests(unittest.TestCase):
    def test_non_prompt_returns_none(self):
        self.assertIsNone(pp.handle_prompt_command("aos hire z"))
        self.assertIsNone(pp.handle_prompt_command("crew create x"))

    def test_unknown_subcommand(self):
        r = pp.handle_prompt_command("prompt bogus")
        self.assertIn("prompt commands", r)

    def test_stats(self):
        r = pp.handle_prompt_command("prompt stats")
        self.assertIn("Prompt packs", r)
        self.assertIn("Sources", r)


if __name__ == "__main__":
    unittest.main()
