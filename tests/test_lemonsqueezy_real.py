"""Real Lemon Squeezy integration tests (offline — no network calls).

Covers:
* metadata truth (base URL, JSON:API headers, capabilities)
* webhook HMAC-SHA256 signature verify (+ tamper)
* credential / production / write gates
* input guards
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import lemonsqueezy_integration as ls  # noqa: E402

_ENV_KEYS = ("LEMONSQUEEZY_API_KEY", "LEMONSQUEEZY_ENV",
             "LEMONSQUEEZY_ALLOW_LIVE", "LEMONSQUEEZY_ALLOW_WRITE",
             "LEMONSQUEEZY_SIGNING_SECRET")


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
        info = ls.lemonsqueezy_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(info["license"], "MIT")
        self.assertEqual(info["base_url"], "https://api.lemonsqueezy.com")
        self.assertEqual(info["default_env"], "sandbox")
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(ls, cap, None)), cap)


class SignatureTests(unittest.TestCase):
    def test_hmac_verify(self):
        body = '{"meta":{"event_name":"subscription_created"}}'
        secret = "whsec_test"
        sig = hmac.new(secret.encode(), body.encode(), hashlib.sha256).hexdigest()
        ok = ls.lemonsqueezy_verify_signature(body, sig, secret)
        self.assertTrue(ok["ok"])
        self.assertTrue(ok["verified"])

        bad = ls.lemonsqueezy_verify_signature(body, "deadbeef", secret)
        self.assertTrue(bad["ok"])
        self.assertFalse(bad["verified"])

    def test_dict_body(self):
        body = {"meta": {"event_name": "order_created"}}
        secret = "whsec_test"
        raw = json.dumps(body, separators=(",", ":"))
        sig = hmac.new(secret.encode(), raw.encode(), hashlib.sha256).hexdigest()
        self.assertTrue(ls.lemonsqueezy_verify_signature(body, sig, secret)["verified"])

    def test_missing_secret(self):
        out = ls.lemonsqueezy_verify_signature("{}", "abc")
        self.assertFalse(out["ok"])
        self.assertIn("signing secret", out["error"])


class GuardTests(_EnvMixin):
    def test_missing_key(self):
        summary = ls.lemonsqueezy_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("LEMONSQUEEZY_API_KEY", summary["error"])
        out = ls.lemonsqueezy_get_me()
        self.assertFalse(out["ok"])
        self.assertIn("LEMONSQUEEZY_API_KEY", out["error"])

    def test_production_gate(self):
        os.environ["LEMONSQUEEZY_API_KEY"] = "key"
        os.environ["LEMONSQUEEZY_ENV"] = "production"
        summary = ls.lemonsqueezy_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("Tier 3", summary["error"])

        os.environ["LEMONSQUEEZY_ALLOW_LIVE"] = "1"
        self.assertTrue(ls.lemonsqueezy_config_summary()["ready"])

    def test_write_gate(self):
        os.environ["LEMONSQUEEZY_API_KEY"] = "key"
        out = ls.lemonsqueezy_create_checkout({"data": {}})
        self.assertFalse(out["ok"])
        self.assertIn("LEMONSQUEEZY_ALLOW_WRITE", out["error"])

    def test_input_guards(self):
        self.assertIn("customer_id", ls.lemonsqueezy_get_customer("")["error"])
        self.assertIn("subscription_id", ls.lemonsqueezy_get_subscription("")["error"])
        self.assertIn("mapping", ls.lemonsqueezy_create_checkout([])["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
