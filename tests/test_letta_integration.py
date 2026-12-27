"""Tests for letta integration."""

import unittest


class LettaIntegrationTests(unittest.TestCase):
    """Integration tests for Letta."""

    def test_is_letta_available(self):
        """Test is_letta_available function."""
        from brain.letta_integration import is_letta_available
        result = is_letta_available()
        self.assertIsInstance(result, bool)

    def test_letta_get_info(self):
        """Test letta_get_info function."""
        from brain.letta_integration import letta_get_info
        result = letta_get_info()
        self.assertIsInstance(result, dict)

    def test_letta_memory_add_and_search(self):
        """Test letta_memory_add and letta_memory_search functions."""
        from brain.letta_integration import letta_memory_add, letta_memory_search

        add_result = letta_memory_add("test content", "test_ns")
        self.assertIsInstance(add_result, str)

        search_result = letta_memory_search("test", "test_ns")
        self.assertIsInstance(search_result, list)


if __name__ == "__main__":
    unittest.main()
