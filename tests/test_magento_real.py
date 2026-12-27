"""Real Magento 2 integration tests (offline — no network calls).

Covers:
* metadata + capabilities
* credential / production / write gates
* input guards
"""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import magento_integration as mg  # noqa: E402

_ENV_KEYS = ("MAGENTO_BASE_URL", "MAGENTO_ADMIN_USERNAME", "MAGENTO_ADMIN_PASSWORD",
             "MAGENTO_ACCESS_TOKEN", "MAGENTO_ENV", "MAGENTO_ALLOW_LIVE",
             "MAGENTO_ALLOW_WRITE")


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
        info = mg.magento_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(info["default_env"], "sandbox")
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(mg, cap, None)), cap)


class GuardTests(_EnvMixin):
    def test_missing_credentials(self):
        summary = mg.magento_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("MAGENTO_BASE_URL", summary["error"])
        out = mg.magento_list_products()
        self.assertFalse(out["ok"])
        self.assertIn("MAGENTO_BASE_URL", out["error"])

    def test_production_gate(self):
        os.environ["MAGENTO_BASE_URL"] = "https://magento.example"
        os.environ["MAGENTO_ACCESS_TOKEN"] = "tok"
        os.environ["MAGENTO_ENV"] = "production"
        summary = mg.magento_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("Tier 3", summary["error"])

        os.environ["MAGENTO_ALLOW_LIVE"] = "1"
        self.assertTrue(mg.magento_config_summary()["ready"])

    def test_write_gate(self):
        os.environ["MAGENTO_BASE_URL"] = "https://magento.example"
        os.environ["MAGENTO_ACCESS_TOKEN"] = "tok"
        out = mg.magento_update_product("SKU-1", {"name": "x"})
        self.assertFalse(out["ok"])
        self.assertIn("MAGENTO_ALLOW_WRITE", out["error"])

    def test_token_from_env(self):
        os.environ["MAGENTO_BASE_URL"] = "https://magento.example"
        os.environ["MAGENTO_ACCESS_TOKEN"] = "tok"
        out = mg.magento_auth_token()
        self.assertTrue(out["ok"])
        self.assertEqual(out["token"], "tok")

    def test_input_guards(self):
        self.assertIn("sku", mg.magento_get_product("")["error"])
        self.assertIn("order_id", mg.magento_get_order("")["error"])
        self.assertIn("customer_id", mg.magento_get_customer("")["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
