"""Tests for pipecat integration."""

import unittest
from unittest.mock import patch


class PipecatIntegrationTests(unittest.TestCase):
    """Integration tests for Pipecat."""

    def test_is_pipecat_available(self):
        """Test is_pipecat_available function."""
        from brain.pipecat_integration import is_pipecat_available
        result = is_pipecat_available()
        self.assertIsInstance(result, bool)

    def test_pipecat_get_info(self):
        """Test pipecat_get_info function."""
        from brain.pipecat_integration import pipecat_get_info
        result = pipecat_get_info()
        self.assertIsInstance(result, dict)
        self.assertEqual(result["license"], "BSD-2-Clause")

    def test_memory_uses_oktimas_memory_without_sdk_install(self):
        from brain.pipecat_integration import pipecat_add_memory
        with patch("brain.memory_layer.mem_add", return_value="stored") as add:
            self.assertEqual(pipecat_add_memory("voice task"), "stored")
        add.assert_called_once_with("[pipecat] voice task", ns="pipecat")


if __name__ == "__main__":
    unittest.main()
