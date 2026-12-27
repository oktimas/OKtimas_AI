"""Tests for promptfoo integration."""

import unittest


class PromptfooIntegrationTests(unittest.TestCase):
    """Integration tests for Promptfoo."""

    def test_is_promptfoo_available(self):
        """Test is_promptfoo_available function."""
        from brain.promptfoo_integration import is_promptfoo_available
        result = is_promptfoo_available()
        self.assertIsInstance(result, bool)

    def test_promptfoo_get_info(self):
        """Test promptfoo_get_info function."""
        from brain.promptfoo_integration import promptfoo_get_info
        result = promptfoo_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
