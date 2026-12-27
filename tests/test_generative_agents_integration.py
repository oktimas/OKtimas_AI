"""Tests for generative_agents integration."""

import unittest


class GenerativeAgentsIntegrationTests(unittest.TestCase):
    """Integration tests for Generative Agents."""

    def test_is_generative_agents_available(self):
        """Test is_generative_agents_available function."""
        from brain.generative_agents_integration import is_generative_agents_available
        result = is_generative_agents_available()
        self.assertIsInstance(result, bool)

    def test_generative_agents_get_info(self):
        """Test generative_agents_get_info function."""
        from brain.generative_agents_integration import generative_agents_get_info
        result = generative_agents_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
