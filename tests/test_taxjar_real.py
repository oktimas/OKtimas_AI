"""Real TaxJar integration tests (offline — no network calls).

Covers:
* MIT metadata + sandbox/production hosts
* credential / production / write gates
* input guards
"""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import taxjar_integration as tj  # noqa: E402

_ENV_KEYS = ("TAXJAR_API_KEY", "TAXJAR_ENV", "TAXJAR_ALLOW_LIVE", "TAXJAR_ALLOW_WRITE")


class _EnvMixin(unittest.TestCase):
    def setUp(self):
        self._saved = {key: os.environ.get(key) for key in _ENV_KEYS}
        for key in _ENV_KEYS:
            os.environ.pop(key, None)

    def tearDown(self):
        for key, value in self._saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


class InfoTests(unittest.TestCase):
    def test_metadata(self):
        info = tj.taxjar_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(info["license"], "MIT")
        self.assertEqual(info["default_env"], "sandbox")
        self.assertEqual(info["base_urls"]["sandbox"], "https://api.sandbox.taxjar.com/v2")
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(tj, cap, None)), cap)


class GuardTests(_EnvMixin):
    def test_missing_key(self):
        summary = tj.taxjar_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("TAXJAR_API_KEY", summary["error"])
        out = tj.taxjar_categories()
        self.assertFalse(out["ok"])
        self.assertIn("TAXJAR_API_KEY", out["error"])

    def test_production_gate(self):
        os.environ["TAXJAR_API_KEY"] = "key"
        os.environ["TAXJAR_ENV"] = "production"
        summary = tj.taxjar_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("Tier 3", summary["error"])

        os.environ["TAXJAR_ALLOW_LIVE"] = "1"
        self.assertTrue(tj.taxjar_config_summary()["ready"])

    def test_write_gate(self):
        os.environ["TAXJAR_API_KEY"] = "key"
        out = tj.taxjar_calculate_tax({"to_zip": "90210"})
        self.assertFalse(out["ok"])
        self.assertIn("TAXJAR_ALLOW_WRITE", out["error"])

    def test_input_guards(self):
        self.assertIn("zip_code", tj.taxjar_rates_for_location("")["error"])
        self.assertIn("transaction_id", tj.taxjar_get_order("")["error"])
        self.assertIn("mapping", tj.taxjar_create_order([])["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
