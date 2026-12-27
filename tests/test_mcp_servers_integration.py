"""Tests for mcp_servers integration."""

import unittest
from unittest.mock import patch


class MCPServersIntegrationTests(unittest.TestCase):
    """Integration tests for MCP Servers."""

    def test_is_mcp_servers_available(self):
        """Test is_mcp_servers_available function."""
        from brain.mcp_servers_integration import is_mcp_servers_available
        result = is_mcp_servers_available()
        self.assertIsInstance(result, bool)

    def test_mcp_servers_get_info(self):
        """Test mcp_servers_get_info function."""
        from brain.mcp_servers_integration import mcp_servers_get_info
        result = mcp_servers_get_info()
        self.assertIsInstance(result, dict)
        self.assertIn("name", result)

    @patch("brain.mcp_servers_integration._MCP_SERVERS_AVAILABLE", True)
    @patch("brain.mcp_servers_integration._logger")
    def test_mcp_servers_start_server(self, mock_logger):
        """Test mcp_servers_start_server function."""
        from brain.mcp_servers_integration import mcp_servers_start_server
        config_path = "/tmp/test_config.json"
        result = mcp_servers_start_server(config_path)
        self.assertIsInstance(result, dict)
        self.assertEqual(result["status"], "success")
        mock_logger.info.assert_called_with(f"Starting MCP server with config: {config_path}")

    @patch("brain.mcp_servers_integration._MCP_SERVERS_AVAILABLE", True)
    @patch("brain.mcp_servers_integration._logger")
    def test_mcp_servers_stop_server(self, mock_logger):
        """Test mcp_servers_stop_server function."""
        from brain.mcp_servers_integration import mcp_servers_stop_server
        server_id = "test-server-1"
        result = mcp_servers_stop_server(server_id)
        self.assertIsInstance(result, dict)
        self.assertEqual(result["status"], "success")
        mock_logger.info.assert_called_with(f"Stopping MCP server: {server_id}")


if __name__ == "__main__":
    unittest.main()
