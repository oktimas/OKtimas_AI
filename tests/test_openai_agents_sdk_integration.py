"""Tests for openai_agents_sdk integration."""

import unittest


class OpenAIAgentsSDKIntegrationTests(unittest.TestCase):
    """Integration tests for OpenAI Agents SDK."""

    def test_is_openai_agents_sdk_available(self):
        """Test is_openai_agents_sdk_available function."""
        from brain.openai_agents_sdk_integration import is_openai_agents_sdk_available
        result = is_openai_agents_sdk_available()
        self.assertIsInstance(result, bool)

    def test_openai_agents_sdk_get_info(self):
        """Test openai_agents_sdk_get_info function."""
        from brain.openai_agents_sdk_integration import openai_agents_sdk_get_info
        result = openai_agents_sdk_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
