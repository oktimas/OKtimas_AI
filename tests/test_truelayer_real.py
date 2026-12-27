"""Real TrueLayer integration tests (offline — no network calls).

Covers:
* Apache-2.0/MIT metadata truth + capability surface
* hosted-auth URL construction (pure function)
* credential guard + production Tier 3 gates (data + payments)
* official signing library round-trip (sign → verify, tamper detection)
* empty-token input guards
"""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import truelayer_integration as tl  # noqa: E402

_ENV_KEYS = ("TRUELAYER_CLIENT_ID", "TRUELAYER_CLIENT_SECRET", "TRUELAYER_ENV",
             "TRUELAYER_ALLOW_LIVE", "TRUELAYER_ALLOW_PAYMENTS",
             "TRUELAYER_SIGNING_KID", "TRUELAYER_SIGNING_PRIVATE_KEY",
             "TRUELAYER_SIGNING_KEY_FILE")


def _ec_keypair() -> tuple[str, str]:
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import ec

    key = ec.generate_private_key(ec.SECP521R1())
    private_pem = key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ).decode()
    public_pem = key.public_key().public_bytes(
        serialization.Encoding.PEM,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode()
    return private_pem, public_pem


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
    def test_license_and_repo(self):
        info = tl.truelayer_get_info()
        self.assertEqual(info["license"], "Apache-2.0 OR MIT")
        self.assertEqual(info["repo"], "https://github.com/TrueLayer/truelayer-signing")
        self.assertEqual(info["package"], "truelayer-signing")
        self.assertEqual(info["default_env"], "sandbox")
        self.assertTrue(info["available"])

    def test_capabilities_callable(self):
        for name in tl.truelayer_get_info()["capabilities"]:
            self.assertTrue(callable(getattr(tl, name, None)), name)


class AuthUrlTests(_EnvMixin):
    def test_auth_url_requires_redirect(self):
        out = tl.truelayer_auth_url(client_id="cid")
        self.assertFalse(out["ok"])
        self.assertIn("redirect_uri", out["error"])

    def test_auth_url_sandbox_shape(self):
        out = tl.truelayer_auth_url(redirect_uri="https://app.example/cb", client_id="cid")
        self.assertTrue(out["ok"])
        self.assertEqual(out["env"], "sandbox")
        url = out["url"]
        self.assertTrue(url.startswith("https://auth.truelayer-sandbox.com/?"))
        for needle in ("response_type=code", "client_id=cid", "redirect_uri=", "scope="):
            self.assertIn(needle, url)


class GuardTests(_EnvMixin):
    def test_missing_credentials(self):
        self.assertFalse(tl.truelayer_config_summary()["ready"])
        out = tl.truelayer_exchange_code("code", "https://app.example/cb")
        self.assertFalse(out["ok"])
        self.assertIn("TRUELAYER_CLIENT_ID", out["error"])

    def test_production_requires_live_gate(self):
        os.environ["TRUELAYER_CLIENT_ID"] = "cid"
        os.environ["TRUELAYER_CLIENT_SECRET"] = "secret"
        os.environ["TRUELAYER_ENV"] = "production"
        summary = tl.truelayer_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("Tier 3", summary["error"])

        os.environ["TRUELAYER_ALLOW_LIVE"] = "1"
        summary = tl.truelayer_config_summary()
        self.assertTrue(summary["ready"])
        self.assertEqual(summary["api_host"], "https://api.truelayer.com")

    def test_production_payments_need_extra_gate(self):
        os.environ["TRUELAYER_CLIENT_ID"] = "cid"
        os.environ["TRUELAYER_CLIENT_SECRET"] = "secret"
        os.environ["TRUELAYER_ENV"] = "production"
        os.environ["TRUELAYER_ALLOW_LIVE"] = "1"
        out = tl.truelayer_create_payment("token", {"amount_in_minor": 100})
        self.assertFalse(out["ok"])
        self.assertEqual(out.get("tier"), 3)
        self.assertIn("TRUELAYER_ALLOW_PAYMENTS", out["error"])

    def test_empty_inputs_rejected(self):
        for out in (tl.truelayer_get_accounts(""),
                    tl.truelayer_get_account("", "a"),
                    tl.truelayer_get_balance("", "a"),
                    tl.truelayer_get_transactions("", "a"),
                    tl.truelayer_get_payment("", "p"),
                    tl.truelayer_refresh("")):
            self.assertFalse(out["ok"])
            self.assertIn("required", out["error"])


class SigningTests(unittest.TestCase):
    def test_sign_and_verify_roundtrip(self):
        private_pem, public_pem = _ec_keypair()
        body = '{"amount_in_minor":100,"currency":"GBP"}'
        headers = {"Idempotency-Key": "idem-1"}
        signed = tl.truelayer_sign_request(
            "POST", "/payments/v1/payments", body, headers=headers,
            kid="kid-test", private_key_pem=private_pem)
        self.assertTrue(signed["ok"], signed)
        self.assertTrue(signed["tl_signature"])

        checked = tl.truelayer_verify_webhook(
            signed["tl_signature"], body, public_key_pem=public_pem,
            method="POST", path="/payments/v1/payments", headers=headers)
        self.assertTrue(checked["ok"], checked)

        tampered = tl.truelayer_verify_webhook(
            signed["tl_signature"], '{"amount_in_minor":999}', public_key_pem=public_pem,
            method="POST", path="/payments/v1/payments", headers=headers)
        self.assertFalse(tampered["ok"])

    def test_verify_requires_a_key(self):
        out = tl.truelayer_verify_webhook("x.y.z", "{}")
        self.assertFalse(out["ok"])
        self.assertIn("public_key_pem", out["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
