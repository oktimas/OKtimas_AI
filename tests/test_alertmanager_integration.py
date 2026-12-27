"""Tests for alertmanager integration."""

import unittest


class AlertmanagerIntegrationTests(unittest.TestCase):
    """Integration tests for Alertmanager."""

    def test_is_alertmanager_available(self):
        """Test is_alertmanager_available function."""
        from brain.alertmanager_integration import is_alertmanager_available
        result = is_alertmanager_available()
        self.assertIsInstance(result, bool)

    def test_alertmanager_get_info(self):
        """Test alertmanager_get_info function."""
        from brain.alertmanager_integration import alertmanager_get_info
        result = alertmanager_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
