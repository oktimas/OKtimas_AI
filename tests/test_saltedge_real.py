"""Real Salt Edge integration tests (offline — no network calls).

Covers:
* metadata truth (API v6, base URL, capability surface)
* RSA-SHA256 request signing + webhook verification round-trip
* signed header shape (App-id / Secret / Expires-at / Signature)
* credential / write / production gates
* input guards
"""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import saltedge_integration as se  # noqa: E402

_ENV_KEYS = ("SALTEDGE_APP_ID", "SALTEDGE_SECRET", "SALTEDGE_PRIVATE_KEY",
             "SALTEDGE_PRIVATE_KEY_FILE", "SALTEDGE_ENV",
             "SALTEDGE_ALLOW_WRITE", "SALTEDGE_ALLOW_LIVE")


def _rsa_keypair() -> tuple[str, str]:
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import rsa

    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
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
    def test_metadata(self):
        info = se.saltedge_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(info["api_version"], "v6")
        self.assertEqual(info["base_url"], "https://www.saltedge.com/api/v6")
        self.assertEqual(info["default_env"], "sandbox")
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(se, cap, None)), cap)


class SigningTests(unittest.TestCase):
    def test_sign_and_verify_webhook(self):
        private_pem, public_pem = _rsa_keypair()
        url = "https://www.saltedge.com/api/v6/countries"
        signed = se.saltedge_signature("GET", url, private_key_pem=private_pem)
        self.assertTrue(signed["ok"], signed)
        self.assertTrue(signed["signature"])

        message = f"{signed['expire']}|GET|{url}|"
        checked = se.saltedge_verify_webhook(public_pem, message, signed["signature"])
        self.assertTrue(checked["ok"], checked)
        self.assertTrue(checked["verified"])

        wrong = se.saltedge_verify_webhook(public_pem, "tampered", signed["signature"])
        self.assertFalse(wrong["verified"])

    def test_signature_requires_key(self):
        out = se.saltedge_signature("GET", "https://www.saltedge.com/api/v6/countries")
        self.assertFalse(out["ok"])
        self.assertIn("private key", out["error"])


class HeaderTests(_EnvMixin):
    def test_headers_shape(self):
        private_pem, _ = _rsa_keypair()
        os.environ["SALTEDGE_APP_ID"] = "app-1"
        os.environ["SALTEDGE_SECRET"] = "sec-1"
        os.environ["SALTEDGE_PRIVATE_KEY"] = private_pem
        out = se.saltedge_headers("GET", "https://www.saltedge.com/api/v6/countries")
        self.assertTrue(out["ok"], out)
        headers = out["headers"]
        for key in ("App-id", "Secret", "Expires-at", "Signature", "Accept"):
            self.assertIn(key, headers)
        self.assertEqual(headers["App-id"], "app-1")

    def test_missing_credentials(self):
        out = se.saltedge_headers("GET", "https://www.saltedge.com/api/v6/countries")
        self.assertFalse(out["ok"])
        self.assertIn("SALTEDGE_APP_ID", out["error"])


class GateTests(_EnvMixin):
    def test_config_not_ready_without_creds(self):
        summary = se.saltedge_config_summary()
        self.assertFalse(summary["ready"])

    def test_write_gate(self):
        private_pem, _ = _rsa_keypair()
        os.environ["SALTEDGE_APP_ID"] = "app-1"
        os.environ["SALTEDGE_SECRET"] = "sec-1"
        os.environ["SALTEDGE_PRIVATE_KEY"] = private_pem
        out = se.saltedge_create_customer("customer-1")
        self.assertFalse(out["ok"])
        self.assertIn("SALTEDGE_ALLOW_WRITE", out["error"])

    def test_production_gate(self):
        private_pem, _ = _rsa_keypair()
        os.environ["SALTEDGE_APP_ID"] = "app-1"
        os.environ["SALTEDGE_SECRET"] = "sec-1"
        os.environ["SALTEDGE_PRIVATE_KEY"] = private_pem
        os.environ["SALTEDGE_ENV"] = "production"
        summary = se.saltedge_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("Tier 3", summary["error"])

    def test_input_guards(self):
        for out in (se.saltedge_get_connection(""),
                    se.saltedge_delete_connection(""),
                    se.saltedge_create_customer("")):
            self.assertFalse(out["ok"])
            self.assertIn("required", out["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
