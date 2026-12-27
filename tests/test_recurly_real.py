"""Real Recurly integration tests (offline — no network calls).

Covers:
* MIT official SDK metadata
* credential / production / write gates
* client construction with fake key (no network)
* input guards
"""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import recurly_integration as rc  # noqa: E402

_ENV_KEYS = ("RECURLY_API_KEY", "RECURLY_ENV", "RECURLY_ALLOW_LIVE",
             "RECURLY_ALLOW_WRITE", "RECURLY_BASE_URL")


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
        info = rc.recurly_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(info["license"], "MIT")
        self.assertEqual(info["package"], "recurly")
        self.assertEqual(info["default_env"], "sandbox")
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(rc, cap, None)), cap)


class GuardTests(_EnvMixin):
    def test_missing_key(self):
        summary = rc.recurly_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("RECURLY_API_KEY", summary["error"])

    def test_production_gate(self):
        os.environ["RECURLY_API_KEY"] = "key"
        os.environ["RECURLY_ENV"] = "production"
        summary = rc.recurly_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("Tier 3", summary["error"])

        os.environ["RECURLY_ALLOW_LIVE"] = "1"
        self.assertTrue(rc.recurly_config_summary()["ready"])

    def test_write_gate(self):
        os.environ["RECURLY_API_KEY"] = "key"
        out = rc.recurly_create_account({"code": "acct-1"})
        self.assertFalse(out["ok"])
        self.assertIn("RECURLY_ALLOW_WRITE", out["error"])

    def test_client_construction(self):
        os.environ["RECURLY_API_KEY"] = "key"
        client, info = rc._client()
        self.assertTrue(info["ok"], info)
        self.assertTrue(hasattr(client, "list_accounts"))

    def test_input_guards(self):
        self.assertIn("account_id", rc.recurly_get_account("")["error"])
        self.assertIn("subscription_id", rc.recurly_get_subscription("")["error"])
        self.assertIn("invoice_number", rc.recurly_get_invoice("")["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
