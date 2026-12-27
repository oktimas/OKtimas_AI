"""Tests for opik integration."""

import unittest


class OpikIntegrationTests(unittest.TestCase):
    """Integration tests for Opik."""

    def test_is_opik_available(self):
        """Test is_opik_available function."""
        from brain.opik_integration import is_opik_available
        result = is_opik_available()
        self.assertIsInstance(result, bool)

    def test_opik_get_info(self):
        """Test opik_get_info function."""
        from brain.opik_integration import opik_get_info
        result = opik_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
