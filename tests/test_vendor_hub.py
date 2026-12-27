# File: tests/test_vendor_hub.py
"""Vendor Hub tests — all repos registered & discoverable."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import vendor_hub as vh


class VendorHubTests(unittest.TestCase):
    def test_status_string(self):
        s = vh.hub_status()
        self.assertTrue(s.startswith("🟢"))

    def test_check_all_returns_dict(self):
        r = vh.check_all()
        self.assertIsInstance(r, dict)
        self.assertGreater(len(r), 0)

    def test_core_packages_live(self):
        checks = vh.check_all()
        for name in ["numpy", "pandas", "requests", "sympy"]:
            self.assertTrue(checks.get(name), f"{name} should be importable")


if __name__ == "__main__":
    unittest.main()
