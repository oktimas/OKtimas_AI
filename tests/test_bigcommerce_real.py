"""Real BigCommerce integration tests (offline — no network calls).

Covers:
* MIT official SDK metadata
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

from brain import bigcommerce_integration as bc  # noqa: E402

_ENV_KEYS = ("BIGCOMMERCE_STORE_HASH", "BIGCOMMERCE_CLIENT_ID",
             "BIGCOMMERCE_ACCESS_TOKEN", "BIGCOMMERCE_ENV",
             "BIGCOMMERCE_ALLOW_LIVE", "BIGCOMMERCE_ALLOW_WRITE")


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
        info = bc.bigcommerce_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(info["license"], "MIT")
        self.assertEqual(info["package"], "bigcommerce")
        self.assertEqual(info["default_env"], "sandbox")
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(bc, cap, None)), cap)


class GuardTests(_EnvMixin):
    def test_missing_credentials(self):
        summary = bc.bigcommerce_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("BIGCOMMERCE_STORE_HASH", summary["error"])
        out = bc.bigcommerce_list_products()
        self.assertFalse(out["ok"])
        self.assertIn("BIGCOMMERCE_STORE_HASH", out["error"])

    def test_production_gate(self):
        os.environ["BIGCOMMERCE_STORE_HASH"] = "abc123"
        os.environ["BIGCOMMERCE_CLIENT_ID"] = "cid"
        os.environ["BIGCOMMERCE_ACCESS_TOKEN"] = "tok"
        os.environ["BIGCOMMERCE_ENV"] = "production"
        summary = bc.bigcommerce_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("Tier 3", summary["error"])

        os.environ["BIGCOMMERCE_ALLOW_LIVE"] = "1"
        self.assertTrue(bc.bigcommerce_config_summary()["ready"])

    def test_write_gate(self):
        os.environ["BIGCOMMERCE_STORE_HASH"] = "abc123"
        os.environ["BIGCOMMERCE_CLIENT_ID"] = "cid"
        os.environ["BIGCOMMERCE_ACCESS_TOKEN"] = "tok"
        out = bc.bigcommerce_create_product({"name": "Test"})
        self.assertFalse(out["ok"])
        self.assertIn("BIGCOMMERCE_ALLOW_WRITE", out["error"])

    def test_client_construction(self):
        os.environ["BIGCOMMERCE_STORE_HASH"] = "abc123"
        os.environ["BIGCOMMERCE_CLIENT_ID"] = "cid"
        os.environ["BIGCOMMERCE_ACCESS_TOKEN"] = "tok"
        client, info = bc._client()
        self.assertTrue(info["ok"], info)
        self.assertTrue(hasattr(client, "Products"))
        self.assertTrue(hasattr(client.Products, "all"))

    def test_input_guards(self):
        self.assertIn("product_id", bc.bigcommerce_get_product("")["error"])
        self.assertIn("order_id", bc.bigcommerce_get_order("")["error"])
        self.assertIn("customer_id", bc.bigcommerce_get_customer("")["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
