"""Tests for livekit_agents integration."""

import unittest
from unittest.mock import patch


class LiveKitAgentsIntegrationTests(unittest.TestCase):
    """Integration tests for LiveKit Agents."""

    def test_is_livekit_agents_available(self):
        """Test is_livekit_agents_available function."""
        from brain.livekit_agents_integration import is_livekit_agents_available
        result = is_livekit_agents_available()
        self.assertIsInstance(result, bool)

    def test_livekit_agents_get_info(self):
        """Test livekit_agents_get_info function."""
        from brain.livekit_agents_integration import livekit_agents_get_info
        result = livekit_agents_get_info()
        self.assertIsInstance(result, dict)
        self.assertEqual(result["license"], "Apache-2.0")

    def test_memory_uses_oktimas_memory_without_sdk_install(self):
        from brain.livekit_agents_integration import livekit_agents_add_memory
        with patch("brain.memory_layer.mem_add", return_value="stored") as add:
            self.assertEqual(livekit_agents_add_memory("voice task"), "stored")
        add.assert_called_once_with("[livekit_agents] voice task", ns="livekit_agents")


if __name__ == "__main__":
    unittest.main()
