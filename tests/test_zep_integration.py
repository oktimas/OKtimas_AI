"""Tests for zep integration."""

import unittest


class ZepIntegrationTests(unittest.TestCase):
    """Integration tests for Zep."""

    def test_is_zep_available(self):
        """Test is_zep_available function."""
        from brain.zep_integration import is_zep_available
        result = is_zep_available()
        self.assertIsInstance(result, bool)

    def test_zep_get_info(self):
        """Test zep_get_info function."""
        from brain.zep_integration import zep_get_info
        result = zep_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
