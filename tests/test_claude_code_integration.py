"""Tests for claude_code integration."""

import unittest


class ClaudeCodeIntegrationTests(unittest.TestCase):
    """Integration tests for Claude Code."""

    def test_is_claude_code_available(self):
        """Test is_claude_code_available function."""
        from brain.claude_code_integration import is_claude_code_available
        result = is_claude_code_available()
        self.assertIsInstance(result, bool)

    def test_claude_code_get_info(self):
        """Test claude_code_get_info function."""
        from brain.claude_code_integration import claude_code_get_info
        result = claude_code_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
