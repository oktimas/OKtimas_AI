"""Real Tink integration tests (offline — no network calls).

Covers:
* metadata truth (api.tink.com, Link URL, capability surface)
* Tink Link URL builder
* credential / production / payments gates
* empty-input guards + token cache clearing
"""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import tink_integration as tk  # noqa: E402

_ENV_KEYS = ("TINK_CLIENT_ID", "TINK_CLIENT_SECRET", "TINK_ENV",
             "TINK_ALLOW_LIVE", "TINK_ALLOW_PAYMENTS")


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
        info = tk.tink_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(info["api_url"], "https://api.tink.com")
        self.assertEqual(info["default_env"], "sandbox")
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(tk, cap, None)), cap)


class LinkUrlTests(_EnvMixin):
    def test_requires_redirect(self):
        out = tk.tink_link_url(client_id="cid")
        self.assertFalse(out["ok"])
        self.assertIn("redirect_uri", out["error"])

    def test_link_url_shape(self):
        out = tk.tink_link_url(redirect_uri="https://app.example/cb", client_id="cid",
                               market="SE", locale="en_US")
        self.assertTrue(out["ok"])
        self.assertTrue(out["url"].startswith("https://link.tink.com/1.0/transactions/connect-accounts?"))
        for needle in ("client_id=cid", "redirect_uri=", "market=SE", "locale=en_US"):
            self.assertIn(needle, out["url"])


class GuardTests(_EnvMixin):
    def test_missing_credentials(self):
        summary = tk.tink_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("TINK_CLIENT_ID", summary["error"])
        out = tk.tink_get_access_token()
        self.assertFalse(out["ok"])
        self.assertIn("TINK_CLIENT_ID", out["error"])

    def test_production_gate(self):
        os.environ["TINK_CLIENT_ID"] = "cid"
        os.environ["TINK_CLIENT_SECRET"] = "secret"
        os.environ["TINK_ENV"] = "production"
        summary = tk.tink_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("Tier 3", summary["error"])

        os.environ["TINK_ALLOW_LIVE"] = "1"
        self.assertTrue(tk.tink_config_summary()["ready"])

    def test_production_payments_gate(self):
        os.environ["TINK_CLIENT_ID"] = "cid"
        os.environ["TINK_CLIENT_SECRET"] = "secret"
        os.environ["TINK_ENV"] = "production"
        os.environ["TINK_ALLOW_LIVE"] = "1"
        out = tk.tink_create_payment_request({"amount": 1})
        self.assertFalse(out["ok"])
        self.assertEqual(out.get("tier"), 3)
        self.assertIn("TINK_ALLOW_PAYMENTS", out["error"])

    def test_empty_inputs(self):
        self.assertIn("access_token", tk.tink_api_get("/api/v1/x", "")["error"])
        self.assertIn("path", tk.tink_api_get("", "token")["error"])
        self.assertIn("request_id", tk.tink_get_transfers("")["error"])

    def test_token_cache_clear(self):
        out = tk.tink_clear_token_cache()
        self.assertTrue(out["ok"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
