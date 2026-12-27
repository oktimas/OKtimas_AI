"""Tests for agent_zero integration."""

import unittest


class AgentZeroIntegrationTests(unittest.TestCase):
    """Integration tests for AgentZero."""

    def test_is_agent_zero_available(self):
        """Test is_agent_zero_available function."""
        from brain.agent_zero_integration import is_agent_zero_available
        result = is_agent_zero_available()
        self.assertIsInstance(result, bool)

    def test_agent_zero_get_info(self):
        """Test agent_zero_get_info function."""
        from brain.agent_zero_integration import agent_zero_get_info
        result = agent_zero_get_info()
        self.assertIsInstance(result, dict)
        self.assertIn("name", result)

    def test_agent_zero_memory_add_and_search(self):
        """Test agent_zero_memory_add and agent_zero_memory_search functions."""
        from brain.agent_zero_integration import agent_zero_memory_add, agent_zero_memory_search

        add_result = agent_zero_memory_add("test", "test_ns")
        self.assertIsInstance(add_result, str)

        search_result = agent_zero_memory_search("test", "test_ns")
        self.assertIsInstance(search_result, list)


if __name__ == "__main__":
    unittest.main()
