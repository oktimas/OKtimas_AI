"""Real PrestaShop integration tests (offline — no network calls).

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

from brain import prestashop_integration as ps  # noqa: E402

_ENV_KEYS = ("PRESTASHOP_BASE_URL", "PRESTASHOP_API_KEY", "PRESTASHOP_ENV",
             "PRESTASHOP_ALLOW_LIVE", "PRESTASHOP_ALLOW_WRITE")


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
        info = ps.prestashop_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(info["default_env"], "sandbox")
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(ps, cap, None)), cap)


class GuardTests(_EnvMixin):
    def test_missing_credentials(self):
        summary = ps.prestashop_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("PRESTASHOP_BASE_URL", summary["error"])
        out = ps.prestashop_list_products()
        self.assertFalse(out["ok"])
        self.assertIn("PRESTASHOP_BASE_URL", out["error"])

    def test_production_gate(self):
        os.environ["PRESTASHOP_BASE_URL"] = "https://shop.example"
        os.environ["PRESTASHOP_API_KEY"] = "key"
        os.environ["PRESTASHOP_ENV"] = "production"
        summary = ps.prestashop_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("Tier 3", summary["error"])

        os.environ["PRESTASHOP_ALLOW_LIVE"] = "1"
        self.assertTrue(ps.prestashop_config_summary()["ready"])

    def test_write_gate(self):
        os.environ["PRESTASHOP_BASE_URL"] = "https://shop.example"
        os.environ["PRESTASHOP_API_KEY"] = "key"
        out = ps.prestashop_create_resource("products", "<prestashop/>")
        self.assertFalse(out["ok"])
        self.assertIn("PRESTASHOP_ALLOW_WRITE", out["error"])

    def test_write_inputs(self):
        os.environ["PRESTASHOP_BASE_URL"] = "https://shop.example"
        os.environ["PRESTASHOP_API_KEY"] = "key"
        out = ps.prestashop_create_resource("products", "")
        self.assertFalse(out["ok"])
        self.assertIn("xml_body", out["error"])

    def test_input_guards(self):
        self.assertIn("product_id", ps.prestashop_get_product("")["error"])
        self.assertIn("order_id", ps.prestashop_get_order("")["error"])
        self.assertIn("customer_id", ps.prestashop_get_customer("")["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
