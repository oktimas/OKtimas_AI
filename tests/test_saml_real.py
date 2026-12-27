"""Real SAML 2.0 metadata tests (offline — no network calls)."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import saml_integration as saml  # noqa: E402

_IDP_XML = """<md:EntityDescriptor xmlns:md="urn:oasis:names:tc:SAML:2.0:metadata"
    xmlns:ds="http://www.w3.org/2000/09/xmldsig#"
    entityID="https://idp.example/metadata">
  <md:IDPSSODescriptor protocolSupportEnumeration="urn:oasis:names:tc:SAML:2.0:protocol">
    <md:KeyDescriptor use="signing">
      <ds:KeyInfo><ds:X509Data><ds:X509Certificate>MIIBdummy</ds:X509Certificate></ds:X509Data></ds:KeyInfo>
    </md:KeyDescriptor>
    <md:SingleSignOnService Binding="urn:oasis:names:tc:SAML:2.0:bindings:HTTP-Redirect"
        Location="https://idp.example/sso"/>
  </md:IDPSSODescriptor>
</md:EntityDescriptor>"""

_SP_XML = """<md:EntityDescriptor xmlns:md="urn:oasis:names:tc:SAML:2.0:metadata"
    entityID="https://sp.example/metadata">
  <md:SPSSODescriptor protocolSupportEnumeration="urn:oasis:names:tc:SAML:2.0:protocol">
    <md:AssertionConsumerService Binding="urn:oasis:names:tc:SAML:2.0:bindings:HTTP-POST"
        Location="https://sp.example/acs" index="0"/>
  </md:SPSSODescriptor>
</md:EntityDescriptor>"""


class InfoTests(unittest.TestCase):
    def test_metadata(self):
        info = saml.saml_get_info()
        self.assertTrue(info["available"])
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(saml, cap, None)), cap)


class ParseTests(unittest.TestCase):
    def test_parse_idp(self):
        out = saml.saml_parse_metadata(_IDP_XML)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["entity_count"], 1)
        ent = out["entities"][0]
        self.assertEqual(ent["entity_id"], "https://idp.example/metadata")
        self.assertEqual(ent["roles"], ["idp"])
        self.assertEqual(ent["sso_endpoints"][0]["location"], "https://idp.example/sso")
        self.assertEqual(ent["certificates"], 1)

    def test_parse_sp(self):
        out = saml.saml_parse_metadata(_SP_XML)
        self.assertTrue(out["ok"], out)
        ent = out["entities"][0]
        self.assertEqual(ent["roles"], ["sp"])
        self.assertEqual(ent["acs_endpoints"][0]["location"], "https://sp.example/acs")

    def test_validate_idp(self):
        out = saml.saml_validate_metadata(_IDP_XML)
        self.assertTrue(out["ok"], out)
        self.assertTrue(out["valid"], out)

    def test_validate_missing_parts(self):
        bad = "<md:EntityDescriptor xmlns:md='urn:oasis:names:tc:SAML:2.0:metadata'></md:EntityDescriptor>"
        out = saml.saml_validate_metadata(bad)
        self.assertTrue(out["ok"])
        self.assertFalse(out["valid"])
        self.assertTrue(out["issues"])

    def test_invalid_xml(self):
        out = saml.saml_parse_metadata("<not xml")
        self.assertFalse(out["ok"])
        self.assertFalse(saml.saml_parse_metadata("")["ok"])


class NetworkGateTests(unittest.TestCase):
    def test_fetch_refused_without_flag(self):
        saved = os.environ.pop("SAML_ALLOW_NETWORK", None)
        try:
            out = saml.saml_fetch_metadata("https://idp.example/metadata")
            self.assertFalse(out["ok"])
            self.assertTrue(out.get("network"))
            self.assertIn("SAML_ALLOW_NETWORK", out["error"])
        finally:
            if saved is not None:
                os.environ["SAML_ALLOW_NETWORK"] = saved

    def test_fetch_requires_url(self):
        self.assertIn("url", saml.saml_fetch_metadata("")["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
