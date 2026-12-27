"""Real Visa (VDP / Visa Direct) integration tests — offline, no network.

Covers:
* X-Pay-Token HMAC algorithm against an independently computed vector
* request preparation (apikey URL + x-pay-token + x-request-id)
* credential / production / payments gates
* info/metadata truth
"""

from __future__ import annotations

import hashlib
import hmac
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import visa_integration as vi  # noqa: E402

_ENV_KEYS = ("VISA_API_BASE_URL", "VISA_VDP_API_KEY", "VISA_VDP_API_KEY_SS",
             "VISA_ENV", "VISA_ALLOW_LIVE", "VISA_ALLOW_PAYMENTS",
             "VISA_VDP_USER_ID", "VISA_VDP_PASSWORD",
             "VISA_VDP_CLIENT_CERT_PATH", "VISA_VDP_PRIVATE_KEY_PATH",
             "VISA_VDP_CA_CERT_PATH")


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


class XPayTokenTests(unittest.TestCase):
    def test_verified_vector(self):
        url = "https://sandbox.api.visa.com/vdp/helloworld?apikey=KEY"
        ts = 1700000000
        secret = "SECRET"
        out = vi.visa_xpay_token(secret, url, body="", timestamp=ts)
        self.assertTrue(out["ok"], out)
        pre_hash = f"{ts}helloworldapikey=KEY"
        expected = "xv2:%d:%s" % (
            ts, hmac.new(secret.encode(), pre_hash.encode(), hashlib.sha256).hexdigest())
        self.assertEqual(out["token"], expected)
        self.assertEqual(out["pre_hash"], pre_hash)

    def test_body_is_part_of_hash(self):
        url = "https://sandbox.api.visa.com/vdp/hello?apikey=K"
        a = vi.visa_xpay_token("S", url, body="", timestamp=1)
        b = vi.visa_xpay_token("S", url, body={"x": 1}, timestamp=1)
        self.assertNotEqual(a["token"], b["token"])

    def test_missing_inputs(self):
        self.assertFalse(vi.visa_xpay_token("", "https://x")["ok"])
        self.assertFalse(vi.visa_xpay_token("S", "")["ok"])


class PrepareTests(_EnvMixin):
    def test_prepare_shape(self):
        os.environ["VISA_VDP_API_KEY"] = "KEY"
        os.environ["VISA_VDP_API_KEY_SS"] = "SECRET"
        out = vi.visa_prepare_request("GET", "/vdp/helloworld")
        self.assertTrue(out["ok"], out)
        self.assertIn("?apikey=KEY", out["url"])
        self.assertIn("x-pay-token", out["headers"])
        self.assertTrue(out["headers"]["x-pay-token"].startswith("xv2:"))
        self.assertEqual(len(out["headers"]["x-request-id"]), 36)

    def test_missing_credentials(self):
        out = vi.visa_prepare_request("GET", "/vdp/helloworld")
        self.assertFalse(out["ok"])
        self.assertIn("VISA_VDP_API_KEY", out["error"])


class GateTests(_EnvMixin):
    def _set_creds(self):
        os.environ["VISA_VDP_API_KEY"] = "KEY"
        os.environ["VISA_VDP_API_KEY_SS"] = "SECRET"

    def test_production_gate(self):
        self._set_creds()
        os.environ["VISA_ENV"] = "production"
        summary = vi.visa_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("Tier 3", summary["error"])

        os.environ["VISA_ALLOW_LIVE"] = "1"
        self.assertTrue(vi.visa_config_summary()["ready"])

    def test_payments_gate(self):
        self._set_creds()
        os.environ["VISA_ENV"] = "production"
        os.environ["VISA_ALLOW_LIVE"] = "1"
        out = vi.visa_direct_push_funds({"amount": "1"})
        self.assertFalse(out["ok"])
        self.assertEqual(out.get("tier"), 3)
        self.assertIn("VISA_ALLOW_PAYMENTS", out["error"])

    def test_endpoint_required(self):
        self._set_creds()
        self.assertIn("endpoint", vi.visa_prepare_request("GET", "")["error"])


class InfoTests(unittest.TestCase):
    def test_info(self):
        info = vi.visa_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(info["license"], "MIT")
        self.assertEqual(info["default_env"], "sandbox")
        self.assertFalse(info["mle_supported"])
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(vi, cap, None)), cap)


if __name__ == "__main__":
    unittest.main(verbosity=2)
