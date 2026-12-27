"""Tests for crawl4ai integration."""

import unittest


class Crawl4AIIntegrationTests(unittest.TestCase):
    """Integration tests for Crawl4AI."""

    def test_is_crawl4ai_available(self):
        """Test is_crawl4ai_available function."""
        from brain.crawl4ai_integration import is_crawl4ai_available
        result = is_crawl4ai_available()
        self.assertIsInstance(result, bool)

    def test_crawl4ai_get_info(self):
        """Test crawl4ai_get_info function."""
        from brain.crawl4ai_integration import crawl4ai_get_info
        result = crawl4ai_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
