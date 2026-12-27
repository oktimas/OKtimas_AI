"""Real SOC/DFIR platforms integration tests (offline — no network calls)."""

from __future__ import annotations

import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import soc_dfir_platforms_integration as sp  # noqa: E402

_ENV_KEYS = ("SOCPLAT_ENV", "SOCPLAT_ALLOW_LIVE", "SOCPLAT_ALLOW_WRITE",
             "WAZUH_URL", "WAZUH_USER", "WAZUH_PASSWORD",
             "VELOCIRAPT_URL", "VELOCIRAPTOR_URL", "VELOCIRAPTOR_API_CONFIG",
             "GRR_URL", "GRR_API_TOKEN", "TIMESKETCH_URL", "TIMESKETCH_TOKEN",
             "DEFECTDOJO_URL", "DEFECTDOJO_TOKEN", "CORTEX_URL", "CORTEX_TOKEN",
             "SPIDERFOOT_URL", "SPIDERFOOT_API_KEY", "SECURITYONION_URL",
             "SECURITYONION_TOKEN", "CUCKOO_URL", "CUCKOO_TOKEN",
             "FARADAY_URL", "FARADAY_TOKEN", "FOSSOLOGY_URL", "FOSSOLOGY_TOKEN")

_RULE_YAML = """rule_id: 12345678-1234-1234-1234-1234567890ab
name: Suspicious PowerShell Download
language: eql
severity: high
risk_score: 73
query: sequence by host.name [process where process.name == "powershell.exe"]
tags:
  - attack.execution
"""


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
        info = sp.soc_dfir_platforms_get_info()
        self.assertTrue(info["available"])
        self.assertIn("463", info["rows"])
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(sp, cap, None)), cap)


class ElasticRulesTests(unittest.TestCase):
    def test_parse_rule(self):
        out = sp.elastic_rules_parse_yaml(_RULE_YAML)
        self.assertTrue(out["ok"], out)
        self.assertTrue(out["valid"], out)
        self.assertEqual(out["rule"]["severity"], "high")
        self.assertEqual(out["rule"]["language"], "eql")

    def test_invalid_rule(self):
        out = sp.elastic_rules_parse_yaml("name: only name\n")
        self.assertTrue(out["ok"])
        self.assertFalse(out["valid"])
        self.assertTrue(out["issues"])

    def test_analyze_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            sub = os.path.join(tmp, "rules")
            os.makedirs(sub)
            with open(os.path.join(sub, "r1.yml"), "w", encoding="utf-8") as fh:
                fh.write(_RULE_YAML)
            with open(os.path.join(sub, "notes.txt"), "w", encoding="utf-8") as fh:
                fh.write("ignore")
            out = sp.elastic_rules_analyze_directory(tmp)
            self.assertTrue(out["ok"], out)
            self.assertEqual(out["rule_count"], 1)
            self.assertEqual(out["severities"], {"high": 1})
            self.assertEqual(out["invalid_count"], 0)

    def test_missing_directory(self):
        self.assertFalse(sp.elastic_rules_analyze_directory("Z:/nope")["ok"])


class BuilderTests(_EnvMixin):
    def test_grr_builder(self):
        os.environ["GRR_URL"] = "https://grr.example"
        os.environ["GRR_API_TOKEN"] = "tok"
        out = sp.grr_build_request("/api/v2/clients", {"count": 5})
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["url"], "https://grr.example/api/v2/clients?count=5")
        self.assertEqual(out["headers"]["Authorization"], "Bearer tok")

    def test_wazuh_builder(self):
        os.environ["WAZUH_URL"] = "https://wazuh.example:55000"
        built = sp.wazuh_build_request("/agents", "jwt-tok", {"limit": 5})
        self.assertTrue(built["ok"], built)
        self.assertEqual(built["url"], "https://wazuh.example:55000/agents?limit=5")
        self.assertEqual(built["headers"]["Authorization"], "Bearer jwt-tok")

    def test_defectdojo_builder(self):
        os.environ["DEFECTDOJO_URL"] = "https://dd.example"
        os.environ["DEFECTDOJO_TOKEN"] = "dd-tok"
        built = sp.defectdojo_build_request("/api/v2/findings/", {"limit": 10})
        self.assertEqual(built["url"], "https://dd.example/api/v2/findings/?limit=10")
        self.assertEqual(built["headers"]["Authorization"], "Token dd-tok")

    def test_spiderfoot_builder(self):
        os.environ["SPIDERFOOT_URL"] = "http://sf.example:5001"
        os.environ["SPIDERFOOT_API_KEY"] = "sf-key"
        built = sp.spiderfoot_build_request("/api/v1/scans")
        self.assertEqual(built["headers"]["Authorization"], "Bearer sf-key")

    def test_timesketch_builder(self):
        os.environ["TIMESKETCH_URL"] = "https://ts.example"
        os.environ["TIMESKETCH_TOKEN"] = "ts-tok"
        out = sp.timesketch_build_request("/api/v1/sketches/")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["headers"]["Authorization"], "Bearer ts-tok")

    def test_cuckoo_builder(self):
        os.environ["CUCKOO_URL"] = "http://cuckoo.example:8090"
        out = sp.cuckoo_build_request("/api/v1/tasks/")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["url"], "http://cuckoo.example:8090/api/v1/tasks/")

    def test_velociraptor_builder(self):
        os.environ["VELOCIRAPTOR_URL"] = "https://velo.example:8000"
        out = sp.velociraptor_build_request()
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["url"], "https://velo.example:8000/api/v1/GetClients")


class GuardTests(_EnvMixin):
    def test_missing_credentials(self):
        self.assertIn("WAZUH_URL", sp.wazuh_authenticate()["error"])
        self.assertIn("GRR_URL", sp.grr_build_request()["error"])
        self.assertIn("DEFECTDOJO_URL", sp.defectdojo_list_findings()["error"])
        self.assertIn("TIMESKETCH_URL", sp.timesketch_list_sketches()["error"])
        self.assertIn("VELOCIRAPTOR_URL", sp.velociraptor_build_request()["error"])
        self.assertIn("SPIDERFOOT_URL", sp.spiderfoot_build_request()["error"])

    def test_production_gate(self):
        os.environ["GRR_URL"] = "https://grr.example"
        os.environ["GRR_API_TOKEN"] = "tok"
        os.environ["SOCPLAT_ENV"] = "production"
        out = sp.grr_build_request()
        self.assertFalse(out["ok"])
        self.assertIn("Tier 3", out["error"])
        os.environ["SOCPLAT_ALLOW_LIVE"] = "1"
        self.assertTrue(sp.grr_build_request()["ok"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
