"""Tests for gpt_researcher integration."""

import unittest


class GPTResearcherIntegrationTests(unittest.TestCase):
    """Integration tests for GPT Researcher."""

    def test_is_gpt_researcher_available(self):
        """Test is_gpt_researcher_available function."""
        from brain.gpt_researcher_integration import is_gpt_researcher_available
        result = is_gpt_researcher_available()
        self.assertIsInstance(result, bool)

    def test_gpt_researcher_get_info(self):
        """Test gpt_researcher_get_info function."""
        from brain.gpt_researcher_integration import gpt_researcher_get_info
        result = gpt_researcher_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
