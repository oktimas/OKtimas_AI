"""Tests for mastra integration."""

import unittest


class MastraIntegrationTests(unittest.TestCase):
    """Integration tests for Mastra."""

    def test_is_mastra_available(self):
        """Test is_mastra_available function."""
        from brain.mastra_integration import is_mastra_available
        result = is_mastra_available()
        self.assertIsInstance(result, bool)

    def test_mastra_get_info(self):
        """Test mastra_get_info function."""
        from brain.mastra_integration import mastra_get_info
        result = mastra_get_info()
        self.assertIsInstance(result, dict)
        self.assertIn("name", result)

    def test_mastra_memory_add_and_search(self):
        """Test mastra_memory_add and mastra_memory_search functions."""
        from brain.mastra_integration import mastra_memory_add, mastra_memory_search

        add_result = mastra_memory_add("test", "test_ns")
        self.assertIsInstance(add_result, str)

        search_result = mastra_memory_search("test", "test_ns")
        self.assertIsInstance(search_result, list)


if __name__ == "__main__":
    unittest.main()
