"""Tests for continue integration."""

import unittest


class ContinueIntegrationTests(unittest.TestCase):
    """Integration tests for Continue."""

    def test_is_continue_available(self):
        """Test is_continue_available function."""
        from brain.continue_integration import is_continue_available
        result = is_continue_available()
        self.assertIsInstance(result, bool)

    def test_continue_get_info(self):
        """Test continue_get_info function."""
        from brain.continue_integration import continue_get_info
        result = continue_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
