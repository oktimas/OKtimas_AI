"""Tests for agentops integration."""

import unittest


class AgentOpsIntegrationTests(unittest.TestCase):
    """Integration tests for AgentOps."""

    def test_is_agentops_available(self):
        """Test is_agentops_available function."""
        from brain.agentops_integration import is_agentops_available
        result = is_agentops_available()
        self.assertIsInstance(result, bool)

    def test_agentops_get_info(self):
        """Test agentops_get_info function."""
        from brain.agentops_integration import agentops_get_info
        result = agentops_get_info()
        self.assertIsInstance(result, dict)
        self.assertIn("name", result)

    def test_agentops_memory_add_and_search(self):
        """Test agentops_memory_add and agentops_memory_search functions."""
        from brain.agentops_integration import agentops_memory_add, agentops_memory_search

        add_result = agentops_memory_add("test", "test_ns")
        self.assertIsInstance(add_result, str)

        search_result = agentops_memory_search("test", "test_ns")
        self.assertIsInstance(search_result, list)


if __name__ == "__main__":
    unittest.main()
