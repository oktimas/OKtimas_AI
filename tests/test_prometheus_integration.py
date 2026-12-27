"""Tests for prometheus integration."""

import unittest


class PrometheusIntegrationTests(unittest.TestCase):
    """Integration tests for Prometheus."""

    def test_is_prometheus_available(self):
        """Test is_prometheus_available function."""
        from brain.prometheus_integration import is_prometheus_available
        result = is_prometheus_available()
        self.assertIsInstance(result, bool)

    def test_prometheus_get_info(self):
        """Test prometheus_get_info function."""
        from brain.prometheus_integration import prometheus_get_info
        result = prometheus_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
