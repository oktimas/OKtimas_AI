"""Tests for uptime_kuma integration."""

import unittest


class UptimeKumaIntegrationTests(unittest.TestCase):
    """Integration tests for Uptime Kuma."""

    def test_is_uptime_kuma_available(self):
        """Test is_uptime_kuma_available function."""
        from brain.uptime_kuma_integration import is_uptime_kuma_available
        result = is_uptime_kuma_available()
        self.assertIsInstance(result, bool)

    def test_uptime_kuma_get_info(self):
        """Test uptime_kuma_get_info function."""
        from brain.uptime_kuma_integration import uptime_kuma_get_info
        result = uptime_kuma_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
