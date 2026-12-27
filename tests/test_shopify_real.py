"""Real Shopify integration tests (offline — no network calls).

Covers:
* MIT official SDK metadata (archived upstream note)
* credential / production gates
* session builder offline (site URL shape) + input guards
"""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import shopify_integration as sh  # noqa: E402

_ENV_KEYS = ("SHOPIFY_SHOP_URL", "SHOPIFY_ACCESS_TOKEN", "SHOPIFY_API_VERSION",
             "SHOPIFY_ENV", "SHOPIFY_ALLOW_LIVE")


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
        info = sh.shopify_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(info["license"], "MIT")
        self.assertEqual(info["package"], "ShopifyAPI")
        self.assertEqual(info["default_env"], "sandbox")
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(sh, cap, None)), cap)


class GuardTests(_EnvMixin):
    def test_missing_credentials(self):
        summary = sh.shopify_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("SHOPIFY_SHOP_URL", summary["error"])
        out = sh.shopify_get_shop()
        self.assertFalse(out["ok"])
        self.assertIn("SHOPIFY_SHOP_URL", out["error"])

    def test_production_gate(self):
        os.environ["SHOPIFY_SHOP_URL"] = "oktimas-test.myshopify.com"
        os.environ["SHOPIFY_ACCESS_TOKEN"] = "shpat_fake"
        os.environ["SHOPIFY_ENV"] = "production"
        summary = sh.shopify_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("Tier 3", summary["error"])

        os.environ["SHOPIFY_ALLOW_LIVE"] = "1"
        self.assertTrue(sh.shopify_config_summary()["ready"])

    def test_session_builder(self):
        os.environ["SHOPIFY_SHOP_URL"] = "oktimas-test.myshopify.com"
        os.environ["SHOPIFY_ACCESS_TOKEN"] = "shpat_fake"
        session, info = sh._make_session()
        self.assertTrue(info["ok"], info)
        self.assertIn("oktimas-test.myshopify.com", session.site)
        self.assertIn("/admin/api/", session.site)

    def test_input_guards(self):
        self.assertIn("customer_id", sh.shopify_get_customer("")["error"])
        self.assertIn("product_id", sh.shopify_get_product("")["error"])
        self.assertIn("order_id", sh.shopify_get_order("")["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
