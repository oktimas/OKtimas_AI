"""Tests for grafana_oncall integration."""

import unittest


class GrafanaOnCallIntegrationTests(unittest.TestCase):
    """Integration tests for Grafana OnCall."""

    def test_is_grafana_oncall_available(self):
        """Test is_grafana_oncall_available function."""
        from brain.grafana_oncall_integration import is_grafana_oncall_available
        result = is_grafana_oncall_available()
        self.assertIsInstance(result, bool)

    def test_grafana_oncall_get_info(self):
        """Test grafana_oncall_get_info function."""
        from brain.grafana_oncall_integration import grafana_oncall_get_info
        result = grafana_oncall_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
