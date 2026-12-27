"""Real WooCommerce integration tests (offline — no network calls).

Covers:
* MIT official SDK metadata + wc/v3
* credential / production / write gates
* client construction with fake creds (no network)
* input guards
"""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import woocommerce_integration as wc  # noqa: E402

_ENV_KEYS = ("WOOCOMMERCE_URL", "WOOCOMMERCE_CONSUMER_KEY",
             "WOOCOMMERCE_CONSUMER_SECRET", "WOOCOMMERCE_ENV",
             "WOOCOMMERCE_ALLOW_LIVE", "WOOCOMMERCE_ALLOW_WRITE")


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
        info = wc.woocommerce_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(info["license"], "MIT")
        self.assertEqual(info["package"], "woocommerce")
        self.assertEqual(info["api_version"], "wc/v3")
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(wc, cap, None)), cap)


class GuardTests(_EnvMixin):
    def test_missing_credentials(self):
        summary = wc.woocommerce_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("WOOCOMMERCE_URL", summary["error"])
        out = wc.woocommerce_list_products()
        self.assertFalse(out["ok"])
        self.assertIn("WOOCOMMERCE_URL", out["error"])

    def test_production_gate(self):
        os.environ["WOOCOMMERCE_URL"] = "https://store.example"
        os.environ["WOOCOMMERCE_CONSUMER_KEY"] = "ck"
        os.environ["WOOCOMMERCE_CONSUMER_SECRET"] = "cs"
        os.environ["WOOCOMMERCE_ENV"] = "production"
        summary = wc.woocommerce_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("Tier 3", summary["error"])

        os.environ["WOOCOMMERCE_ALLOW_LIVE"] = "1"
        self.assertTrue(wc.woocommerce_config_summary()["ready"])

    def test_write_gate(self):
        os.environ["WOOCOMMERCE_URL"] = "https://store.example"
        os.environ["WOOCOMMERCE_CONSUMER_KEY"] = "ck"
        os.environ["WOOCOMMERCE_CONSUMER_SECRET"] = "cs"
        out = wc.woocommerce_create_product({"name": "Test"})
        self.assertFalse(out["ok"])
        self.assertIn("WOOCOMMERCE_ALLOW_WRITE", out["error"])

    def test_client_construction(self):
        os.environ["WOOCOMMERCE_URL"] = "https://store.example"
        os.environ["WOOCOMMERCE_CONSUMER_KEY"] = "ck"
        os.environ["WOOCOMMERCE_CONSUMER_SECRET"] = "cs"
        client, info = wc._client()
        self.assertTrue(info["ok"], info)
        self.assertTrue(hasattr(client, "get"))

    def test_input_guards(self):
        self.assertIn("product_id", wc.woocommerce_get_product("")["error"])
        self.assertIn("order_id", wc.woocommerce_get_order("")["error"])
        self.assertIn("customer_id", wc.woocommerce_get_customer("")["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
