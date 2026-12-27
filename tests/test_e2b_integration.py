"""Tests for e2b integration."""

import unittest


class E2BIntegrationTests(unittest.TestCase):
    """Integration tests for E2B."""

    def test_is_e2b_available(self):
        """Test is_e2b_available function."""
        from brain.e2b_integration import is_e2b_available
        result = is_e2b_available()
        self.assertIsInstance(result, bool)

    def test_e2b_get_info(self):
        """Test e2b_get_info function."""
        from brain.e2b_integration import e2b_get_info
        result = e2b_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
