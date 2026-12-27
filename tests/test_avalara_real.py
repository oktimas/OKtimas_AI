"""Real Avalara AvaTax tests (offline — no network calls).

Covers:
* official Apache-2.0 SDK metadata
* credential guard + sandbox default + production Tier 3 gate
* client construction with Basic auth (offline)
* input guards
"""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import avalara_integration as av  # noqa: E402

_ENV_KEYS = ("AVALARA_USERNAME", "AVALARA_PASSWORD", "AVALARA_ENV",
             "AVALARA_ALLOW_LIVE", "AVALARA_APP_NAME", "AVALARA_APP_VERSION")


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
        info = av.avalara_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertEqual(info["package"], "avalara")
        self.assertEqual(info["default_env"], "sandbox")
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(av, cap, None)), cap)


class GuardTests(_EnvMixin):
    def test_missing_credentials(self):
        summary = av.avalara_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("AVALARA_USERNAME", summary["error"])
        out = av.avalara_ping()
        self.assertFalse(out["ok"])
        self.assertIn("AVALARA_USERNAME", out["error"])

    def test_production_gate(self):
        os.environ["AVALARA_USERNAME"] = "user"
        os.environ["AVALARA_PASSWORD"] = "pass"
        os.environ["AVALARA_ENV"] = "production"
        summary = av.avalara_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("Tier 3", summary["error"])

        os.environ["AVALARA_ALLOW_LIVE"] = "1"
        self.assertTrue(av.avalara_config_summary()["ready"])

    def test_client_basic_auth(self):
        os.environ["AVALARA_USERNAME"] = "user"
        os.environ["AVALARA_PASSWORD"] = "pass"
        client, info = av._client()
        self.assertTrue(info["ok"], info)
        self.assertIsNotNone(client)
        self.assertEqual(type(client.auth).__name__, "HTTPBasicAuth")

    def test_input_guards(self):
        self.assertIn("required", av.avalara_get_transaction("", "")["error"])
        self.assertIn("required", av.avalara_void_transaction("c", "")["error"])
        self.assertIn("date", av.avalara_tax_rates_by_zip("")["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
