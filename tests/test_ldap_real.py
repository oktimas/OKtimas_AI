"""Real LDAP (389 DS / OpenLDAP) integration tests (offline — no network calls)."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import ldap_integration as ldap_mod  # noqa: E402

_ENV_KEYS = ("LDAP_SERVER", "LDAP_PORT", "LDAP_BIND_DN", "LDAP_PASSWORD",
             "LDAP_BASE_DN", "LDAP_USE_SSL", "LDAP_START_TLS",
             "LDAP_ENV", "LDAP_ALLOW_LIVE")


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
        info = ldap_mod.ldap_get_info()
        self.assertTrue(info["available"])
        self.assertTrue(info["read_only"])
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(ldap_mod, cap, None)), cap)


class ParseServerTests(unittest.TestCase):
    def test_parse_variants(self):
        a = ldap_mod._parse_server("ldap://dir.example:389")
        self.assertEqual((a["host"], a["port"], a["use_ssl"]), ("dir.example", 389, False))
        b = ldap_mod._parse_server("ldaps://dir.example")
        self.assertEqual((b["host"], b["port"], b["use_ssl"]), ("dir.example", 636, True))
        c = ldap_mod._parse_server("dir.example")
        self.assertEqual((c["host"], c["port"], c["use_ssl"]), ("dir.example", 389, False))


class GuardTests(_EnvMixin):
    def test_missing_credentials(self):
        summary = ldap_mod.ldap_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("LDAP_SERVER", summary["error"])
        out = ldap_mod.ldap_search()
        self.assertFalse(out["ok"])
        self.assertIn("LDAP_SERVER", out["error"])

    def test_production_gate(self):
        os.environ["LDAP_SERVER"] = "ldap://dir.example"
        os.environ["LDAP_BIND_DN"] = "cn=admin,dc=example,dc=com"
        os.environ["LDAP_PASSWORD"] = "pw"
        os.environ["LDAP_ENV"] = "production"
        summary = ldap_mod.ldap_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("Tier 3", summary["error"])

        os.environ["LDAP_ALLOW_LIVE"] = "1"
        self.assertTrue(ldap_mod.ldap_config_summary()["ready"])

    def test_missing_bind_dn(self):
        os.environ["LDAP_SERVER"] = "ldap://dir.example"
        out = ldap_mod.ldap_search()
        self.assertFalse(out["ok"])
        self.assertIn("LDAP_BIND_DN", out["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
