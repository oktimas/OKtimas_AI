"""Tests for cline integration."""

import unittest


class ClineIntegrationTests(unittest.TestCase):
    """Integration tests for Cline."""

    def test_is_cline_available(self):
        """Test is_cline_available function."""
        from brain.cline_integration import is_cline_available
        result = is_cline_available()
        self.assertIsInstance(result, bool)

    def test_cline_get_info(self):
        """Test cline_get_info function."""
        from brain.cline_integration import cline_get_info
        result = cline_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
