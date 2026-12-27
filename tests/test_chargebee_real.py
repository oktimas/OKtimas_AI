"""Real Chargebee integration tests (offline — no network calls).

Covers:
* MIT official SDK metadata
* credential / production / write gates
* client construction with fake credentials (no network)
* input guards
"""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import chargebee_integration as cb  # noqa: E402

_ENV_KEYS = ("CHARGEBEE_API_KEY", "CHARGEBEE_SITE", "CHARGEBEE_ENV",
             "CHARGEBEE_ALLOW_LIVE", "CHARGEBEE_ALLOW_WRITE", "CHARGEBEE_DOMAIN")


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
        info = cb.chargebee_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(info["license"], "MIT")
        self.assertEqual(info["package"], "chargebee")
        self.assertEqual(info["default_env"], "sandbox")
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(cb, cap, None)), cap)


class GuardTests(_EnvMixin):
    def test_missing_credentials(self):
        summary = cb.chargebee_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("CHARGEBEE_API_KEY", summary["error"])

    def test_production_gate(self):
        os.environ["CHARGEBEE_API_KEY"] = "key"
        os.environ["CHARGEBEE_SITE"] = "oktimas-test"
        os.environ["CHARGEBEE_ENV"] = "production"
        summary = cb.chargebee_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("Tier 3", summary["error"])

        os.environ["CHARGEBEE_ALLOW_LIVE"] = "1"
        self.assertTrue(cb.chargebee_config_summary()["ready"])

    def test_write_gate(self):
        os.environ["CHARGEBEE_API_KEY"] = "key"
        os.environ["CHARGEBEE_SITE"] = "oktimas-test"
        out = cb.chargebee_create_subscription({"plan_id": "basic"})
        self.assertFalse(out["ok"])
        self.assertIn("CHARGEBEE_ALLOW_WRITE", out["error"])

    def test_client_construction(self):
        os.environ["CHARGEBEE_API_KEY"] = "key"
        os.environ["CHARGEBEE_SITE"] = "oktimas-test"
        client, info = cb._client()
        self.assertTrue(info["ok"], info)
        self.assertTrue(hasattr(client, "Subscription"))
        self.assertTrue(hasattr(client, "Customer"))

    def test_input_guards(self):
        self.assertIn("subscription_id", cb.chargebee_get_subscription("")["error"])
        self.assertIn("customer_id", cb.chargebee_get_customer("")["error"])
        self.assertIn("invoice_id", cb.chargebee_get_invoice("")["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
