"""Real Zuora integration tests (offline — no network calls).

Covers:
* MIT official SDK metadata + sandbox hosts
* credential / production gates
* empty-input guards
* SDK API class availability
"""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import zuora_integration as zr  # noqa: E402

_ENV_KEYS = ("ZUORA_CLIENT_ID", "ZUORA_CLIENT_SECRET", "ZUORA_ENV",
             "ZUORA_ALLOW_LIVE", "ZUORA_BASE_URL")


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
        info = zr.zuora_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(info["license"], "MIT")
        self.assertEqual(info["package"], "zuora-sdk")
        self.assertEqual(info["hosts"]["sandbox"], "https://rest.apisandbox.zuora.com")
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(zr, cap, None)), cap)

    def test_sdk_classes(self):
        import zuora_sdk
        for name in ("AccountsApi", "APIHealthApi", "Configuration", "ApiClient"):
            self.assertTrue(hasattr(zuora_sdk, name), name)


class GuardTests(_EnvMixin):
    def test_missing_credentials(self):
        summary = zr.zuora_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("ZUORA_CLIENT_ID", summary["error"])
        out = zr.zuora_auth_token()
        self.assertFalse(out["ok"])
        self.assertIn("ZUORA_CLIENT_ID", out["error"])

    def test_production_gate(self):
        os.environ["ZUORA_CLIENT_ID"] = "cid"
        os.environ["ZUORA_CLIENT_SECRET"] = "secret"
        os.environ["ZUORA_ENV"] = "production"
        summary = zr.zuora_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("Tier 3", summary["error"])

        os.environ["ZUORA_ALLOW_LIVE"] = "1"
        self.assertTrue(zr.zuora_config_summary()["ready"])

    def test_empty_inputs(self):
        for out in (zr.zuora_get_account(""),
                    zr.zuora_get_account_summary(""),
                    zr.zuora_get_account_payment_methods("")):
            self.assertFalse(out["ok"])
            self.assertIn("required", out["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
