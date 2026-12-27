"""Real Paddle integration tests (offline — no network calls).

Covers:
* Apache-2.0 official SDK metadata
* credential / production / write gates
* client construction with sandbox environment (no network)
* input guards
"""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import paddle_integration as pd  # noqa: E402

_ENV_KEYS = ("PADDLE_API_KEY", "PADDLE_ENV", "PADDLE_ALLOW_LIVE", "PADDLE_ALLOW_WRITE")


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
        info = pd.paddle_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertEqual(info["package"], "paddle-python-sdk")
        self.assertEqual(info["default_env"], "sandbox")
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(pd, cap, None)), cap)


class GuardTests(_EnvMixin):
    def test_missing_key(self):
        summary = pd.paddle_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("PADDLE_API_KEY", summary["error"])
        out = pd.paddle_list_customers()
        self.assertFalse(out["ok"])
        self.assertIn("PADDLE_API_KEY", out["error"])

    def test_production_gate(self):
        os.environ["PADDLE_API_KEY"] = "key"
        os.environ["PADDLE_ENV"] = "production"
        summary = pd.paddle_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("Tier 3", summary["error"])

        os.environ["PADDLE_ALLOW_LIVE"] = "1"
        self.assertTrue(pd.paddle_config_summary()["ready"])

    def test_write_gate(self):
        os.environ["PADDLE_API_KEY"] = "key"
        out = pd.paddle_cancel_subscription("sub_123")
        self.assertFalse(out["ok"])
        self.assertIn("PADDLE_ALLOW_WRITE", out["error"])

    def test_client_construction(self):
        os.environ["PADDLE_API_KEY"] = "key"
        client, info = pd._client()
        self.assertTrue(info["ok"], info)
        self.assertTrue(hasattr(client, "customers"))
        self.assertTrue(hasattr(client, "subscriptions"))

    def test_input_guards(self):
        self.assertIn("customer_id", pd.paddle_get_customer("")["error"])
        self.assertIn("transaction_id", pd.paddle_get_transaction("")["error"])
        self.assertIn("subscription_id", pd.paddle_get_subscription("")["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
