"""Tests for voyager integration."""

import unittest


class VoyagerIntegrationTests(unittest.TestCase):
    """Integration tests for Voyager."""

    def test_is_voyager_available(self):
        """Test is_voyager_available function."""
        from brain.voyager_integration import is_voyager_available
        result = is_voyager_available()
        self.assertIsInstance(result, bool)

    def test_voyager_get_info(self):
        """Test voyager_get_info function."""
        from brain.voyager_integration import voyager_get_info
        result = voyager_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
