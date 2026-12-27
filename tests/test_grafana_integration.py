"""Tests for grafana integration."""

import unittest


class GrafanaIntegrationTests(unittest.TestCase):
    """Integration tests for Grafana."""

    def test_is_grafana_available(self):
        """Test is_grafana_available function."""
        from brain.grafana_integration import is_grafana_available
        result = is_grafana_available()
        self.assertIsInstance(result, bool)

    def test_grafana_get_info(self):
        """Test grafana_get_info function."""
        from brain.grafana_integration import grafana_get_info
        result = grafana_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
