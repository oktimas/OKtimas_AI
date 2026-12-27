"""Tests for anthropics/skills import (Wave 17, Feature #1-3)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.skill_packs import registry


class AnthropicSkillsTests(unittest.TestCase):
    def test_count_at_least_19(self):
        anth = [s for s in registry.discover(force=True)
                if s["name"].startswith("anthropic-")]
        self.assertGreaterEqual(len(anth), 19)

    def test_core_skills_present(self):
        for name in ("anthropic-pptx", "anthropic-docx", "anthropic-xlsx",
                     "anthropic-pdf", "anthropic-mcp-builder",
                     "anthropic-frontend-design", "anthropic-claude-api",
                     "anthropic-skill-creator", "anthropic-webapp-testing"):
            self.assertIsNotNone(registry.get_skill(name), name)

    def test_music_generation_present(self):
        self.assertIsNotNone(registry.get_skill("anthropic-music-generation"))

    def test_search_hits_anthropic(self):
        hits = registry.search("claude api")
        self.assertTrue(any(h.startswith("anthropic-") for h in hits))

    def test_attribution_in_body(self):
        s = registry.get_skill("anthropic-pptx")
        if s:
            self.assertIn("anthropics/skills", s["body"])


if __name__ == "__main__":
    unittest.main()
