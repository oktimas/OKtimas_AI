"""Real SOC platforms integration tests (offline — no network calls).

Covers:
* metadata for MISP/OpenCTI/Yeti/TheHive/Shuffle
* pure request builder: URLs, auth header styles per platform
* credential / production / write gates
* input guards
"""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import soc_platforms_integration as soc  # noqa: E402

_ENV_KEYS = ("MISP_URL", "MISP_API_KEY", "OPENCTI_URL", "OPENCTI_API_KEY",
             "YETI_URL", "YETI_API_KEY", "THEHIVE_URL", "THEHIVE_API_KEY",
             "SHUFFLE_URL", "SHUFFLE_API_KEY", "SOC_ENV", "SOC_ALLOW_LIVE",
             "SOC_ALLOW_WRITE")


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
        info = soc.soc_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(set(info["platforms"]), {"misp", "opencti", "yeti", "thehive", "shuffle"})
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(soc, cap, None)), cap)


class BuilderTests(_EnvMixin):
    def setUp(self):
        super().setUp()
        os.environ["MISP_URL"] = "https://misp.example"
        os.environ["MISP_API_KEY"] = "misp-key"
        os.environ["OPENCTI_URL"] = "https://opencti.example"
        os.environ["OPENCTI_API_KEY"] = "octi-key"
        os.environ["YETI_URL"] = "https://yeti.example"
        os.environ["YETI_API_KEY"] = "yeti-key"
        os.environ["THEHIVE_URL"] = "https://thehive.example"
        os.environ["THEHIVE_API_KEY"] = "hive-key"
        os.environ["SHUFFLE_URL"] = "https://shuffle.example"
        os.environ["SHUFFLE_API_KEY"] = "shuf-key"

    def test_misp_headers(self):
        out = soc.soc_build_request("misp", "POST", "/attributes/restSearch",
                                    body={"value": "1.2.3.4", "returnFormat": "json"})
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["url"], "https://misp.example/attributes/restSearch")
        self.assertEqual(out["headers"]["Authorization"], "misp-key")
        self.assertIn("returnFormat", out["body"])

    def test_opencti_headers(self):
        out = soc.soc_build_request("opencti", "POST", "/graphql",
                                    body={"query": "query { me { id } }"})
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["headers"]["Authorization"], "Bearer octi-key")

    def test_yeti_dual_headers(self):
        out = soc.soc_build_request("yeti", "GET", "/api/observables")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["headers"]["Authorization"], "Bearer yeti-key")
        self.assertEqual(out["headers"]["X-API-KEY"], "yeti-key")

    def test_thehive_shuffle_bearer(self):
        h = soc.soc_build_request("thehive", "GET", "/api/v1/status")
        self.assertEqual(h["headers"]["Authorization"], "Bearer hive-key")
        s = soc.soc_build_request("shuffle", "GET", "/api/v1/workflows")
        self.assertEqual(s["headers"]["Authorization"], "Bearer shuf-key")

    def test_params_encoded(self):
        out = soc.soc_build_request("misp", "GET", "/events/index",
                                    params={"limit": 5, "page": 1, "skip": ""})
        self.assertIn("limit=5", out["url"])
        self.assertIn("page=1", out["url"])
        self.assertNotIn("skip=", out["url"])


class GuardTests(_EnvMixin):
    def test_unknown_platform(self):
        out = soc.soc_build_request("nope", "GET", "/x")
        self.assertFalse(out["ok"])
        self.assertIn("unknown platform", out["error"])

    def test_missing_credentials(self):
        out = soc.misp_version()
        self.assertFalse(out["ok"])
        self.assertIn("MISP_URL", out["error"])
        summary = soc.soc_config_summary()
        self.assertEqual(len(summary["platforms"]), 5)
        self.assertTrue(all(not row["ready"] for row in summary["platforms"]))

    def test_production_gate(self):
        os.environ["MISP_URL"] = "https://misp.example"
        os.environ["MISP_API_KEY"] = "k"
        os.environ["SOC_ENV"] = "production"
        summary = soc.soc_config_summary()
        misp_row = [r for r in summary["platforms"] if r["platform"] == "misp"][0]
        self.assertFalse(misp_row["ready"])
        out = soc.soc_build_request("misp", "GET", "/servers/getVersion")
        self.assertFalse(out["ok"])
        self.assertIn("Tier 3", out["error"])

        os.environ["SOC_ALLOW_LIVE"] = "1"
        self.assertTrue(soc.soc_build_request("misp", "GET", "/servers/getVersion")["ok"])

    def test_write_gate(self):
        os.environ["MISP_URL"] = "https://misp.example"
        os.environ["MISP_API_KEY"] = "k"
        os.environ["SHUFFLE_URL"] = "https://shuffle.example"
        os.environ["SHUFFLE_API_KEY"] = "sk"
        out = soc.misp_add_event({"Event": {"info": "test"}})
        self.assertFalse(out["ok"])
        self.assertIn("SOC_ALLOW_WRITE", out["error"])
        out2 = soc.shuffle_run_workflow("wf-1")
        self.assertIn("SOC_ALLOW_WRITE", out2["error"])

    def test_input_guards(self):
        self.assertIn("event_id", soc.misp_get_event("")["error"])
        self.assertIn("query", soc.opencti_graphql("")["error"])
        self.assertIn("workflow_id", soc.shuffle_get_workflow("")["error"])
        self.assertIn("mapping", soc.misp_add_event([])["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
