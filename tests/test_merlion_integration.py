"""Tests for merlion integration."""

import unittest


class MerlionIntegrationTests(unittest.TestCase):
    """Integration tests for Merlion."""

    def test_is_merlion_available(self):
        """Test is_merlion_available function."""
        from brain.merlion_integration import is_merlion_available
        result = is_merlion_available()
        self.assertIsInstance(result, bool)

    def test_merlion_get_info(self):
        """Test merlion_get_info function."""
        from brain.merlion_integration import merlion_get_info
        result = merlion_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
