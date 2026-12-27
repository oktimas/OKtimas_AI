"""Tests for anthropic_skills integration."""

import unittest


class AnthropicSkillsIntegrationTests(unittest.TestCase):
    """Integration tests for Anthropic Skills."""

    def test_is_anthropic_skills_available(self):
        """Test is_anthropic_skills_available function."""
        from brain.anthropic_skills_integration import is_anthropic_skills_available
        result = is_anthropic_skills_available()
        self.assertIsInstance(result, bool)

    def test_anthropic_skills_get_info(self):
        """Test anthropic_skills_get_info function."""
        from brain.anthropic_skills_integration import anthropic_skills_get_info
        result = anthropic_skills_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
