"""Tests for swe_agent integration."""

import unittest


class SWEAgentIntegrationTests(unittest.TestCase):
    """Integration tests for SWE-Agent."""

    def test_is_swe_agent_available(self):
        """Test is_swe_agent_available function."""
        from brain.swe_agent_integration import is_swe_agent_available
        result = is_swe_agent_available()
        self.assertIsInstance(result, bool)

    def test_swe_agent_get_info(self):
        """Test swe_agent_get_info function."""
        from brain.swe_agent_integration import swe_agent_get_info
        result = swe_agent_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
