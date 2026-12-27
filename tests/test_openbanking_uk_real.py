"""Real Open Banking UK (OBIE) integration tests — offline, no network.

Covers:
* official MIT spec presence + summary (19 paths / 48 schemas)
* endpoint listing + schema lookup + payload validation (jsonschema)
* FAPI header builder (financial id, interaction id)
* base_url / token / account guards
* production Tier 3 gates (banking + payments)
"""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import openbanking_uk_integration as ob  # noqa: E402

_ENV_KEYS = ("OB_UK_ENV", "OB_UK_ALLOW_LIVE", "OB_UK_ALLOW_PAYMENTS",
             "OB_UK_FINANCIAL_ID", "OB_UK_CERT_FILE", "OB_UK_KEY_FILE", "OB_UK_SPEC_FILE")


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
        out = ob.ob_uk_spec_summary()
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["license"], "MIT")
        self.assertEqual(out["openapi"], "3.0.0")
        self.assertEqual(out["paths"], 19)
        self.assertEqual(out["schemas"], 48)

    def test_endpoints_and_filter(self):
        out = ob.ob_uk_endpoints()
        self.assertTrue(out["ok"])
        self.assertGreaterEqual(out["count"], 15)
        first = out["endpoints"][0]
        for key in ("path", "method", "operationId", "summary"):
            self.assertIn(key, first)

        filtered = ob.ob_uk_endpoints("software-statement")
        self.assertTrue(filtered["ok"])
        self.assertGreaterEqual(filtered["count"], 1)
        self.assertTrue(all("software-statement" in row["path"].lower()
                            for row in filtered["endpoints"]))

    def test_schema_and_validation(self):
        schema = ob.ob_uk_schema("AuthorisationDomainStatusSchema")
        self.assertTrue(schema["ok"])
        self.assertIn("properties", schema["schema"])

        good = ob.ob_uk_validate({"AuthorizationDomain": "PSD2", "Status": "Active"},
                                 schema_name="AuthorisationDomainStatusSchema")
        self.assertTrue(good["ok"])
        self.assertTrue(good["valid"], good)

        bad = ob.ob_uk_validate({"AuthorizationDomain": "NOPE"},
                                schema_name="AuthorisationDomainStatusSchema")
        self.assertTrue(bad["ok"])
        self.assertFalse(bad["valid"])
        self.assertTrue(bad["errors"])

    def test_unknown_schema(self):
        out = ob.ob_uk_schema("NoSuchSchema")
        self.assertFalse(out["ok"])


class HeaderTests(_EnvMixin):
    def test_requires_financial_id(self):
        out = ob.ob_uk_fapi_headers("")
        self.assertFalse(out["ok"])
        out = ob.ob_uk_fapi_headers("fin-123")
        self.assertTrue(out["ok"])
        headers = out["headers"]
        self.assertEqual(headers["x-fapi-financial-id"], "fin-123")
        self.assertEqual(len(headers["x-fapi-interaction-id"]), 36)
        self.assertIn("Accept", headers)

    def test_customer_ip_and_extra(self):
        out = ob.ob_uk_fapi_headers("fin-123", customer_ip="1.2.3.4",
                                    extra={"x-custom": "v"})
        self.assertEqual(out["headers"]["x-fapi-customer-ip-address"], "1.2.3.4")
        self.assertEqual(out["headers"]["x-custom"], "v")


class GuardTests(_EnvMixin):
    def test_base_url_and_token_required(self):
        self.assertIn("base_url", ob.ob_uk_aisp_accounts("", "token")["error"])
        self.assertIn("access_token", ob.ob_uk_aisp_accounts("https://bank.example", "")["error"])
        self.assertIn("account_id", ob.ob_uk_aisp_balance("https://bank.example", "t", "")["error"])
        self.assertIn("payment_id", ob.ob_uk_pisp_payment_status("https://bank.example", "t", "")["error"])

    def test_production_gate(self):
        os.environ["OB_UK_ENV"] = "production"
        os.environ["OB_UK_FINANCIAL_ID"] = "fin-123"
        summary = ob.openbanking_uk_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("Tier 3", summary["error"])

        out = ob.ob_uk_aisp_accounts("https://bank.example", "token")
        self.assertFalse(out["ok"])
        self.assertEqual(out.get("tier"), 3)

    def test_production_payments_extra_gate(self):
        os.environ["OB_UK_ENV"] = "production"
        os.environ["OB_UK_ALLOW_LIVE"] = "1"
        os.environ["OB_UK_FINANCIAL_ID"] = "fin-123"
        out = ob.ob_uk_pisp_domestic_payment(
            "https://bank.example", "token", {"Data": {}}, financial_id="fin-123")
        self.assertFalse(out["ok"])
        self.assertEqual(out.get("tier"), 3)
        self.assertIn("OB_UK_ALLOW_PAYMENTS", out["error"])


class InfoTests(unittest.TestCase):
    def test_info_shape(self):
        info = ob.openbanking_uk_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(info["license"], "MIT")
        self.assertEqual(info["default_env"], "sandbox")
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(ob, cap, None)), cap)


if __name__ == "__main__":
    unittest.main(verbosity=2)
