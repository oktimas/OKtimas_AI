"""Tests for grafana_loki integration."""

import unittest


class GrafanaLokiIntegrationTests(unittest.TestCase):
    """Integration tests for Grafana Loki."""

    def test_is_grafana_loki_available(self):
        """Test is_grafana_loki_available function."""
        from brain.grafana_loki_integration import is_grafana_loki_available
        result = is_grafana_loki_available()
        self.assertIsInstance(result, bool)

    def test_grafana_loki_get_info(self):
        """Test grafana_loki_get_info function."""
        from brain.grafana_loki_integration import grafana_loki_get_info
        result = grafana_loki_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
