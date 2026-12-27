"""Tests for playwright_mcp integration."""

import unittest


class PlaywrightMCPIntegrationTests(unittest.TestCase):
    """Integration tests for Playwright MCP."""

    def test_is_playwright_mcp_available(self):
        """Test is_playwright_mcp_available function."""
        from brain.playwright_mcp_integration import is_playwright_mcp_available
        result = is_playwright_mcp_available()
        self.assertIsInstance(result, bool)

    def test_playwright_mcp_get_info(self):
        """Test playwright_mcp_get_info function."""
        from brain.playwright_mcp_integration import playwright_mcp_get_info
        result = playwright_mcp_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
