"""Real Finicity / Mastercard Open Banking US tests (offline, no network).

Covers:
* official Apache-2.0 spec presence (139 paths / 802 schemas, api.finicity.com)
* endpoint catalog + schema lookup + payload validation
* credential / production / write gates
* input guards
"""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import finicity_integration as fn  # noqa: E402

_ENV_KEYS = ("FINICITY_PARTNER_ID", "FINICITY_PARTNER_SECRET", "FINICITY_APP_KEY",
             "FINICITY_ENV", "FINICITY_ALLOW_LIVE", "FINICITY_ALLOW_WRITE",
             "FINICITY_SPEC_FILE")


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
        out = fn.finicity_spec_summary()
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["openapi"], "3.0.3")
        self.assertEqual(out["paths"], 139)
        self.assertEqual(out["schemas"], 802)
        self.assertEqual(out["server"], "https://api.finicity.com")
        self.assertEqual(out["license"], "Apache-2.0")

    def test_endpoints_filter(self):
        out = fn.finicity_endpoints()
        self.assertGreaterEqual(out["count"], 100)
        filtered = fn.finicity_endpoints("transactions")
        self.assertGreaterEqual(filtered["count"], 3)
        self.assertTrue(all("transactions" in (row["path"] + row["operationId"]
                                               + row["summary"]).lower()
                            for row in filtered["endpoints"]))

    def test_schema_and_validation(self):
        schema = fn.finicity_schema("LocationMatches")
        self.assertTrue(schema["ok"])
        good = fn.finicity_validate({}, schema_name="LocationMatches")
        self.assertTrue(good["ok"])
        self.assertTrue(good["valid"], good)
        bad = fn.finicity_validate({"locationMatches": 123},
                                   schema_name="LocationMatches")
        self.assertTrue(bad["ok"])
        self.assertFalse(bad["valid"])

    def test_unknown_schema(self):
        self.assertFalse(fn.finicity_schema("NoSuchSchema")["ok"])


class GuardTests(_EnvMixin):
    def test_missing_credentials(self):
        summary = fn.finicity_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("FINICITY_PARTNER_ID", summary["error"])
        out = fn.finicity_auth_token()
        self.assertFalse(out["ok"])
        self.assertIn("FINICITY_PARTNER_ID", out["error"])

    def test_production_gate(self):
        os.environ["FINICITY_PARTNER_ID"] = "pid"
        os.environ["FINICITY_PARTNER_SECRET"] = "secret"
        os.environ["FINICITY_APP_KEY"] = "key"
        os.environ["FINICITY_ENV"] = "production"
        summary = fn.finicity_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("Tier 3", summary["error"])

        os.environ["FINICITY_ALLOW_LIVE"] = "1"
        self.assertTrue(fn.finicity_config_summary()["ready"])

    def test_write_gate(self):
        os.environ["FINICITY_PARTNER_ID"] = "pid"
        os.environ["FINICITY_PARTNER_SECRET"] = "secret"
        os.environ["FINICITY_APP_KEY"] = "key"
        out = fn.finicity_generate_connect_link({"customerId": "1"})
        self.assertFalse(out["ok"])
        self.assertIn("FINICITY_ALLOW_WRITE", out["error"])

    def test_empty_inputs(self):
        self.assertIn("customer_id", fn.finicity_get_customer_accounts("token", "")["error"])
        self.assertIn("required", fn.finicity_get_account("token", "c", "")["error"])
        self.assertIn("path", fn.finicity_api_get("")["error"])


class InfoTests(unittest.TestCase):
    def test_info(self):
        info = fn.finicity_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertEqual(info["host"], "https://api.finicity.com")
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(fn, cap, None)), cap)


if __name__ == "__main__":
    unittest.main(verbosity=2)
