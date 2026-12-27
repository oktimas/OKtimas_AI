"""Tests for firecrawl integration."""

import unittest


class FirecrawlIntegrationTests(unittest.TestCase):
    """Integration tests for Firecrawl."""

    def test_is_firecrawl_available(self):
        """Test is_firecrawl_available function."""
        from brain.firecrawl_integration import is_firecrawl_available
        result = is_firecrawl_available()
        self.assertIsInstance(result, bool)

    def test_firecrawl_get_info(self):
        """Test firecrawl_get_info function."""
        from brain.firecrawl_integration import firecrawl_get_info
        result = firecrawl_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
