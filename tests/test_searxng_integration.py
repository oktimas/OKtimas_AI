"""Tests for searxng integration."""

import unittest


class SearxngIntegrationTests(unittest.TestCase):
    """Integration tests for Searxng."""

    def test_is_searxng_available(self):
        """Test is_searxng_available function."""
        from brain.searxng_integration import is_searxng_available
        result = is_searxng_available()
        self.assertIsInstance(result, bool)

    def test_searxng_get_info(self):
        """Test searxng_get_info function."""
        from brain.searxng_integration import searxng_get_info
        result = searxng_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
