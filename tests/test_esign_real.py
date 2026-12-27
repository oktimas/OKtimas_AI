"""Real e-signature integration tests (offline — no network calls)."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import esign_integration as es  # noqa: E402

_ENV_KEYS = ("ESIGN_ENV", "ESIGN_ALLOW_LIVE", "ESIGN_ALLOW_WRITE",
             "DOCUSIGN_ACCESS_TOKEN", "DOCUSIGN_ACCOUNT_ID", "DOCUSIGN_BASE_URL",
             "DROPBOX_SIGN_ACCESS_TOKEN", "ADOBE_SIGN_ACCESS_TOKEN",
             "ADOBE_SIGN_BASE_URL", "SIGNNOW_ACCESS_TOKEN", "SIGNNOW_BASE_URL")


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
        info = es.esign_get_info()
        self.assertTrue(info["available"])
        self.assertTrue(info["sdk_available"]["docusign"])
        self.assertTrue(info["sdk_available"]["dropbox_sign"])
        self.assertEqual(info["default_env"], "sandbox")
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(es, cap, None)), cap)


class DocusignTests(_EnvMixin):
    def test_missing_credentials(self):
        self.assertIn("DOCUSIGN_ACCESS_TOKEN", es.docusign_list_envelopes()["error"])

    def test_client_construction(self):
        os.environ["DOCUSIGN_ACCESS_TOKEN"] = "tok"
        os.environ["DOCUSIGN_ACCOUNT_ID"] = "acct-1"
        client, info = es.docusign_build_client()
        self.assertTrue(info["ok"], info)
        self.assertIsNotNone(client)
        self.assertEqual(info["host"], "https://demo.docusign.net/restapi")

    def test_send_write_gate(self):
        os.environ["DOCUSIGN_ACCESS_TOKEN"] = "tok"
        os.environ["DOCUSIGN_ACCOUNT_ID"] = "acct-1"
        out = es.docusign_send_envelope({"emailSubject": "Test", "status": "sent"})
        self.assertFalse(out["ok"])
        self.assertIn("ESIGN_ALLOW_WRITE", out["error"])

    def test_production_gate(self):
        os.environ["DOCUSIGN_ACCESS_TOKEN"] = "tok"
        os.environ["DOCUSIGN_ACCOUNT_ID"] = "acct-1"
        os.environ["ESIGN_ENV"] = "production"
        out = es.docusign_build_client()
        _, info = out
        self.assertFalse(info["ok"])
        self.assertIn("Tier 3", info["error"])
        os.environ["ESIGN_ALLOW_LIVE"] = "1"
        _, info2 = es.docusign_build_client()
        self.assertTrue(info2["ok"], info2)

    def test_input_guards(self):
        self.assertIn("envelope_id", es.docusign_get_envelope("")["error"])
        self.assertIn("mapping", es.docusign_send_envelope([])["error"])


class DropboxSignTests(_EnvMixin):
    def test_missing_token(self):
        self.assertIn("DROPBOX_SIGN_ACCESS_TOKEN", es.dropbox_sign_list()["error"])

    def test_client_construction(self):
        os.environ["DROPBOX_SIGN_ACCESS_TOKEN"] = "tok"
        client, info = es.dropbox_sign_build_client()
        self.assertTrue(info["ok"], info)
        self.assertIsNotNone(client)

    def test_send_write_gate(self):
        os.environ["DROPBOX_SIGN_ACCESS_TOKEN"] = "tok"
        out = es.dropbox_sign_send({"title": "Test"})
        self.assertFalse(out["ok"])
        self.assertIn("ESIGN_ALLOW_WRITE", out["error"])

    def test_input_guards(self):
        self.assertIn("signature_request_id", es.dropbox_sign_get("")["error"])


class AdobeTests(_EnvMixin):
    def test_missing_token(self):
        out = es.adobe_sign_get_user()
        self.assertFalse(out["ok"])
        self.assertIn("ADOBE_SIGN_ACCESS_TOKEN", out["error"])

    def test_builder(self):
        os.environ["ADOBE_SIGN_ACCESS_TOKEN"] = "tok"
        out = es.adobe_sign_build_request("/agreements", params={"pageSize": 5})
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["url"],
                         "https://api.na1.echosign.com/api/rest/v6/agreements?pageSize=5")
        self.assertEqual(out["headers"]["Authorization"], "Bearer tok")

    def test_base_override_and_guards(self):
        os.environ["ADOBE_SIGN_ACCESS_TOKEN"] = "tok"
        os.environ["ADOBE_SIGN_BASE_URL"] = "https://api.echosign.example/api/rest/v6"
        out = es.adobe_sign_build_request("/users/me")
        self.assertEqual(out["url"], "https://api.echosign.example/api/rest/v6/users/me")
        self.assertIn("agreement_id", es.adobe_sign_get_agreement("")["error"])


class SignNowTests(_EnvMixin):
    def test_missing_token(self):
        out = es.signnow_get_user()
        self.assertFalse(out["ok"])
        self.assertIn("SIGNNOW_ACCESS_TOKEN", out["error"])

    def test_builder(self):
        os.environ["SIGNNOW_ACCESS_TOKEN"] = "tok"
        out = es.signnow_build_request("/document")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["url"], "https://api.signnow.com/document")
        self.assertEqual(out["headers"]["Authorization"], "Bearer tok")

    def test_input_guards(self):
        self.assertIn("document_id", es.signnow_get_document("")["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
