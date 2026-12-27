"""Tests for camel integration."""

import unittest


class CamelIntegrationTests(unittest.TestCase):
    """Integration tests for Camel."""

    def test_is_camel_available(self):
        """Test is_camel_available function."""
        from brain.camel_integration import is_camel_available
        result = is_camel_available()
        self.assertIsInstance(result, bool)

    def test_camel_get_info(self):
        """Test camel_get_info function."""
        from brain.camel_integration import camel_get_info
        result = camel_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
