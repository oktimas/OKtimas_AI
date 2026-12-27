"""Real Yodlee integration tests (offline — no network calls).

Covers:
* official MIT spec presence (Swagger 2.0, 70 paths / 267 definitions)
* endpoint catalog + schema lookup + payload validation
* credential / production gates
* input guards + base URL defaults
"""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import yodlee_integration as yd  # noqa: E402

_ENV_KEYS = ("YODLEE_CLIENT_ID", "YODLEE_SECRET", "YODLEE_ENV",
             "YODLEE_ALLOW_LIVE", "YODLEE_BASE_URL", "YODLEE_SPEC_FILE")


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


class SpecTests(unittest.TestCase):
    def test_spec_summary(self):
        out = yd.yodlee_spec_summary()
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["swagger"], "2.0")
        self.assertEqual(out["paths"], 70)
        self.assertEqual(out["definitions"], 267)
        self.assertEqual(out["license"], "MIT")

    def test_endpoints_and_filter(self):
        out = yd.yodlee_endpoints()
        self.assertTrue(out["ok"])
        self.assertGreaterEqual(out["count"], 70)
        filtered = yd.yodlee_endpoints("transactions")
        self.assertGreaterEqual(filtered["count"], 1)
        self.assertTrue(all("transactions" in (row["path"] + row["operationId"]
                                               + row["summary"]).lower()
                            for row in filtered["endpoints"]))

    def test_schema_and_validation(self):
        schema = yd.yodlee_schema("YodleeError")
        self.assertTrue(schema["ok"])
        good = yd.yodlee_validate({}, schema_name="YodleeError")
        self.assertTrue(good["ok"])
        self.assertTrue(good["valid"], good)
        bad = yd.yodlee_validate({"errorCode": 123}, schema_name="YodleeError")
        self.assertTrue(bad["ok"])
        self.assertFalse(bad["valid"])

    def test_unknown_schema(self):
        self.assertFalse(yd.yodlee_schema("NoSuchSchema")["ok"])


class GuardTests(_EnvMixin):
    def test_missing_credentials(self):
        out = yd.yodlee_auth_token()
        self.assertFalse(out["ok"])
        self.assertIn("YODLEE_CLIENT_ID", out["error"])

    def test_production_gate(self):
        os.environ["YODLEE_CLIENT_ID"] = "cid"
        os.environ["YODLEE_SECRET"] = "secret"
        os.environ["YODLEE_ENV"] = "production"
        summary = yd.yodlee_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("Tier 3", summary["error"])

        out = yd.yodlee_auth_token()
        self.assertFalse(out["ok"])
        self.assertEqual(out.get("tier"), 3)

    def test_sandbox_default_base_url(self):
        summary = yd.yodlee_config_summary()
        self.assertEqual(summary["env"], "sandbox")
        self.assertEqual(summary["base_url"], "https://sandbox.api.yodlee.com/ysl")

    def test_empty_inputs(self):
        self.assertIn("access_token", yd.yodlee_api_get("/accounts", "")["error"])
        self.assertIn("path", yd.yodlee_api_get("", "token")["error"])


class InfoTests(unittest.TestCase):
    def test_info(self):
        info = yd.yodlee_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(info["license"], "MIT")
        self.assertEqual(info["default_env"], "sandbox")
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(yd, cap, None)), cap)


if __name__ == "__main__":
    unittest.main(verbosity=2)
