"""Real Mastercard integration tests (offline — no network calls).

Covers:
* official MIT libraries available (signer + client encryption)
* OAuth1 RSA-SHA256 Authorization header from a generated PKCS#12 key
* JWE payload encrypt/decrypt round-trip (RSA-OAEP-256 + A256GCM)
* credential / production gates
"""

from __future__ import annotations

import datetime
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import mastercard_integration as mc  # noqa: E402

_ENV_KEYS = ("MASTERCARD_CONSUMER_KEY", "MASTERCARD_SIGNING_KEY",
             "MASTERCARD_SIGNING_KEY_PASSWORD", "MASTERCARD_ENV",
             "MASTERCARD_ALLOW_LIVE", "MASTERCARD_ENCRYPTION_CERT",
             "MASTERCARD_DECRYPTION_KEY", "MASTERCARD_DECRYPTION_KEY_PASSWORD",
             "MASTERCARD_ENCRYPTED_FIELD", "MASTERCARD_BASE_URL")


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


def _make_keypair(tmpdir: str) -> dict:
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.hazmat.primitives.serialization import pkcs12
    from cryptography.x509.oid import NameOID

    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    subject = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "oktimas-test")])
    now = datetime.datetime.now(datetime.timezone.utc)
    cert = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(subject)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - datetime.timedelta(minutes=5))
        .not_valid_after(now + datetime.timedelta(days=1))
        .sign(key, hashes.SHA256())
    )
    cert_pem = cert.public_bytes(serialization.Encoding.PEM)
    key_pem = key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.TraditionalOpenSSL,
        serialization.NoEncryption(),
    )
    p12 = pkcs12.serialize_key_and_certificates(
        b"oktimas", key, cert, None,
        serialization.BestAvailableEncryption(b"pw"),
    )
    cert_path = os.path.join(tmpdir, "cert.pem")
    key_path = os.path.join(tmpdir, "key.pem")
    p12_path = os.path.join(tmpdir, "signer.p12")
    with open(cert_path, "wb") as fh:
        fh.write(cert_pem)
    with open(key_path, "wb") as fh:
        fh.write(key_pem)
    with open(p12_path, "wb") as fh:
        fh.write(p12)
    return {"cert": cert_path, "key": key_path, "p12": p12_path}


class LibraryTests(unittest.TestCase):
    def test_libraries_available(self):
        info = mc.mastercard_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(info["license"], "MIT")
        self.assertEqual(info["default_env"], "sandbox")
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(mc, cap, None)), cap)


class OAuthTests(_EnvMixin):
    def test_authorization_header(self):
        with tempfile.TemporaryDirectory() as tmp:
            files = _make_keypair(tmp)
            out = mc.mastercard_oauth_header(
                "https://sandbox.api.mastercard.com/service", "GET", None,
                consumer_key="consumer-key-123",
                signing_key_path=files["p12"], signing_key_password="pw")
            self.assertTrue(out.get("ok"), out)
            header = out["authorization"]
            self.assertIn('oauth_consumer_key="consumer-key-123"', header)
            self.assertIn('oauth_signature_method="RSA-SHA256"', header)
            self.assertIn("oauth_signature=", header)

    def test_missing_credentials(self):
        out = mc.mastercard_oauth_header("https://x/y", "GET", None)
        self.assertFalse(out["ok"])
        self.assertIn("MASTERCARD_CONSUMER_KEY", out["error"])


class EncryptionTests(_EnvMixin):
    def test_jwe_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            files = _make_keypair(tmp)
            os.environ["MASTERCARD_ENCRYPTION_CERT"] = files["cert"]
            os.environ["MASTERCARD_DECRYPTION_KEY"] = files["key"]
            enc = mc.mastercard_jwe_encrypt(
                {"cardNumber": {"pan": "card-4111111111111111"}},
                {"cardNumber": "$"})
            self.assertTrue(enc.get("ok"), enc)
            self.assertIn("encryptedPayload", enc["data"])

            dec = mc.mastercard_jwe_decrypt(enc["data"],
                                            {"encryptedPayload": "cardNumber"})
            self.assertTrue(dec.get("ok"), dec)
            self.assertEqual(dec["data"]["cardNumber"]["pan"], "card-4111111111111111")

    def test_missing_encryption_config(self):
        out = mc.mastercard_jwe_encrypt({"cardNumber": "1"}, {"cardNumber": "$"})
        self.assertFalse(out["ok"])
        self.assertIn("MASTERCARD_ENCRYPTION_CERT", out["error"])


class GateTests(_EnvMixin):
    def test_production_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            files = _make_keypair(tmp)
            os.environ["MASTERCARD_CONSUMER_KEY"] = "ck"
            os.environ["MASTERCARD_SIGNING_KEY"] = files["p12"]
            os.environ["MASTERCARD_SIGNING_KEY_PASSWORD"] = "pw"
            os.environ["MASTERCARD_ENV"] = "production"
            summary = mc.mastercard_config_summary()
            self.assertFalse(summary["ready"])
            self.assertIn("Tier 3", summary["error"])

            os.environ["MASTERCARD_ALLOW_LIVE"] = "1"
            self.assertTrue(mc.mastercard_config_summary()["ready"])

    def test_config_not_ready(self):
        self.assertFalse(mc.mastercard_config_summary()["ready"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
