"""Tests for weaviate integration."""

import unittest


class WeaviateIntegrationTests(unittest.TestCase):
    """Integration tests for Weaviate."""

    def test_is_weaviate_available(self):
        """Test is_weaviate_available function."""
        from brain.weaviate_integration import is_weaviate_available
        result = is_weaviate_available()
        self.assertIsInstance(result, bool)

    def test_weaviate_get_info(self):
        """Test weaviate_get_info function."""
        from brain.weaviate_integration import weaviate_get_info
        result = weaviate_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
