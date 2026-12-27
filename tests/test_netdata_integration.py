"""Tests for netdata integration."""

import unittest


class NetdataIntegrationTests(unittest.TestCase):
    """Integration tests for Netdata."""

    def test_is_netdata_available(self):
        """Test is_netdata_available function."""
        from brain.netdata_integration import is_netdata_available
        result = is_netdata_available()
        self.assertIsInstance(result, bool)

    def test_netdata_get_info(self):
        """Test netdata_get_info function."""
        from brain.netdata_integration import netdata_get_info
        result = netdata_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
