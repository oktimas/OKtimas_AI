"""Tests for aider integration."""

import unittest


class AiderIntegrationTests(unittest.TestCase):
    """Integration tests for Aider."""

    def test_is_aider_available(self):
        """Test is_aider_available function."""
        from brain.aider_integration import is_aider_available
        result = is_aider_available()
        self.assertIsInstance(result, bool)

    def test_aider_get_info(self):
        """Test aider_get_info function."""
        from brain.aider_integration import aider_get_info
        result = aider_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
