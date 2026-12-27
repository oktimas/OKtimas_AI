"""Real enterprise APIs integration tests (offline — no network calls)."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import enterprise_apis_integration as ent  # noqa: E402

_ENV_KEYS = ("ENTERPRISE_ENV", "ENTERPRISE_ALLOW_LIVE", "ENTERPRISE_ALLOW_WRITE",
             "ESCO_LANGUAGE", "ONET_USERNAME", "ONET_PASSWORD", "AFFINDA_API_KEY",
             "JOBBER_ACCESS_TOKEN", "BAMBOOHR_COMPANY_DOMAIN", "BAMBOOHR_API_KEY",
             "GUSTO_ACCESS_TOKEN", "GUSTO_ENV", "DEEL_ACCESS_TOKEN",
             "REMOTE_ACCESS_TOKEN", "RIPPLING_ACCESS_TOKEN", "EXPENSIFY_AUTH_TOKEN",
             "RAMP_ACCESS_TOKEN", "BREX_ACCESS_TOKEN", "PLEO_API_TOKEN",
             "SPENDESK_API_TOKEN", "COUPA_INSTANCE", "COUPA_API_TOKEN",
             "TRADESHIFT_ACCESS_TOKEN", "TAULIA_API_TOKEN",
             "OPENOWNERSHIP_API_KEY", "UNGM_SEARCH_URL",
             "LIMESURVEY_URL", "LIMESURVEY_USERNAME", "LIMESURVEY_PASSWORD",
             "KOBO_URL", "KOBO_API_TOKEN", "ENKETO_URL", "ENKETO_API_TOKEN",
             "AWS_REGION", "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "SES_SOURCE_EMAIL",
             "CUSTOMERIO_APP_API_KEY", "ITERABLE_API_KEY", "BRAZE_REST_ENDPOINT",
             "BRAZE_API_KEY", "AIRSHIP_APP_KEY", "AIRSHIP_MASTER_SECRET",
             "CLEVERTAP_ACCOUNT_ID", "CLEVERTAP_PASSCODE", "MOENGAGE_APP_ID",
             "MOENGAGE_APP_KEY", "WEBENGAGE_LICENSE_CODE", "WEBENGAGE_API_KEY",
             "AIRCALL_API_ID", "AIRCALL_API_TOKEN", "DIALPAD_API_KEY",
             "GENESYS_ACCESS_TOKEN", "GENESYS_REGION", "VICIDIAL_URL",
             "VICIDIAL_USER", "VICIDIAL_PASSWORD")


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
        info = ent.enterprise_get_info()
        self.assertTrue(info["available"])
        self.assertIn("bamboohr", info["services"])
        self.assertIn("vicidial", info["services"])
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(ent, cap, None)), cap)


class BuilderTests(_EnvMixin):
    def test_esco_public(self):
        out = ent.enterprise_build_request("esco", "/search", params={"text": "data analyst", "language": "en"})
        self.assertTrue(out["ok"], out)
        self.assertIn("ec.europa.eu/esco/api/search?", out["url"])
        self.assertIn("text=data+analyst", out["url"])

    def test_onet_basic(self):
        os.environ["ONET_USERNAME"] = "u"
        os.environ["ONET_PASSWORD"] = "p"
        out = ent.enterprise_build_request("onet", "/online/search", params={"keyword": "nurse"})
        self.assertEqual(out["auth"], ("u", "p"))
        self.assertIn("services.onetcenter.org/ws/online/search?keyword=nurse", out["url"])

    def test_bamboohr_basic(self):
        os.environ["BAMBOOHR_COMPANY_DOMAIN"] = "oktimas"
        os.environ["BAMBOOHR_API_KEY"] = "bh-key"
        out = ent.enterprise_build_request("bamboohr", "/v1/employees/directory")
        self.assertEqual(out["url"], "https://api.bamboohr.com/api/groups/oktimas/v1/employees/directory")
        self.assertEqual(out["auth"], ("bh-key", "x"))

    def test_gusto_sandbox_and_prod(self):
        os.environ["GUSTO_ACCESS_TOKEN"] = "gt"
        out = ent.enterprise_build_request("gusto", "/companies")
        self.assertIn("api.gusto-demo.com/v1/companies", out["url"])
        self.assertEqual(out["headers"]["Authorization"], "Bearer gt")
        os.environ["GUSTO_ENV"] = "production"
        out2 = ent.enterprise_build_request("gusto", "/companies")
        self.assertIn("api.gusto.com/v1/companies", out2["url"])

    def test_affinda_and_jobber(self):
        os.environ["ENTERPRISE_ALLOW_WRITE"] = "1"
        os.environ["AFFINDA_API_KEY"] = "ak"
        a = ent.enterprise_build_request("affinda", "/documents")
        self.assertIn("api.affinda.com/v3/documents", a["url"])
        os.environ["JOBBER_ACCESS_TOKEN"] = "jk"
        j = ent.enterprise_build_request("jobber", "", method="POST", body={"query": "{ account { id } }"})
        self.assertEqual(j["url"], "https://api.getjobber.com/api/graphql")
        self.assertEqual(j["headers"]["X-Jobber-GraphQL-Version"], "2024-01-15")

    def test_expense_services(self):
        os.environ["ENTERPRISE_ALLOW_WRITE"] = "1"
        os.environ["RAMP_ACCESS_TOKEN"] = "rt"
        os.environ["BREX_ACCESS_TOKEN"] = "bt"
        os.environ["PLEO_API_TOKEN"] = "pt"
        os.environ["SPENDESK_API_TOKEN"] = "st"
        self.assertEqual(ent.enterprise_build_request("ramp", "/users")["url"],
                         "https://api.ramp.com/developer/v1/users")
        self.assertEqual(ent.enterprise_build_request("brex", "/users/me")["url"],
                         "https://platform.brexapis.com/v2/users/me")
        self.assertIn("external.api.pleo.io/v1/expenses", ent.enterprise_build_request("pleo", "/expenses")["url"])
        self.assertIn("public-api.spendesk.com/v1/expenses", ent.enterprise_build_request("spendesk", "/expenses")["url"])
        os.environ["EXPENSIFY_AUTH_TOKEN"] = "et"
        e = ent.enterprise_build_request("expensify", "", method="POST", body={"limit": 5})
        self.assertEqual(e["url"], "https://www.expensify.com/api")
        self.assertEqual(e["body"]["authToken"], "et")

    def test_procurement_services(self):
        os.environ["COUPA_INSTANCE"] = "acme"
        os.environ["COUPA_API_TOKEN"] = "ct"
        os.environ["TRADESHIFT_ACCESS_TOKEN"] = "tt"
        os.environ["TAULIA_API_TOKEN"] = "ta"
        self.assertEqual(ent.enterprise_build_request("coupa", "/invoices")["url"],
                         "https://acme.coupahost.com/api/invoices")
        self.assertIn("api.tradeshift.com/tradeshift/rest/external/documents",
                      ent.enterprise_build_request("tradeshift", "/documents")["url"])
        self.assertIn("api.taulia.com/invoices", ent.enterprise_build_request("taulia", "/invoices")["url"])

    def test_gov_survey_services(self):
        os.environ["ENTERPRISE_ALLOW_WRITE"] = "1"
        os.environ["OPENOWNERSHIP_API_KEY"] = "ok"
        oo = ent.enterprise_build_request("openownership", "/search", params={"q": "acme"})
        self.assertIn("api.openownership.org/v0.2/search?", oo["url"])
        self.assertIn("api_key=ok", oo["url"])
        u = ent.enterprise_build_request("ungm", "", method="POST", body={"Keyword": "IT"})
        self.assertEqual(u["url"], "https://www.ungm.org/Public/Notice/Search")
        self.assertEqual(u["method"], "POST")
        os.environ["KOBO_API_TOKEN"] = "kt"
        k = ent.enterprise_build_request("kobo", "/assets.json")
        self.assertEqual(k["headers"]["Authorization"], "Token kt")
        self.assertIn("kf.kobotoolbox.org/api/v2/assets.json", k["url"])
        os.environ["LIMESURVEY_URL"] = "https://survey.example"
        os.environ["LIMESURVEY_USERNAME"] = "admin"
        os.environ["LIMESURVEY_PASSWORD"] = "pw"
        ls = ent.enterprise_build_request("limesurvey", "list_surveys", method="POST")
        self.assertEqual(ls["url"], "https://survey.example/index.php/admin/remotecontrol")
        self.assertEqual(ls["body"]["method"], "list_surveys")
        self.assertEqual(ls["body"]["params"][0], "admin")

    def test_marketing_services(self):
        os.environ["ITERABLE_API_KEY"] = "ik"
        i = ent.enterprise_build_request("iterable", "/campaigns")
        self.assertEqual(i["headers"]["Api-Key"], "ik")
        self.assertIn("api.iterable.com/api/campaigns", i["url"])
        os.environ["CLEVERTAP_ACCOUNT_ID"] = "acc"
        os.environ["CLEVERTAP_PASSCODE"] = "pc"
        c = ent.enterprise_build_request("clevertap", "/listcampaigns")
        self.assertEqual(c["headers"]["X-CleverTap-Passcode"], "pc")
        os.environ["AIRSHIP_APP_KEY"] = "ak"
        os.environ["AIRSHIP_MASTER_SECRET"] = "ms"
        a = ent.enterprise_build_request("airship", "/channels")
        self.assertEqual(a["auth"], ("ak", "ms"))
        os.environ["BRAZE_REST_ENDPOINT"] = "https://rest.iad-01.braze.com"
        os.environ["BRAZE_API_KEY"] = "bk"
        b = ent.enterprise_build_request("braze", "/campaigns/list")
        self.assertEqual(b["url"], "https://rest.iad-01.braze.com/campaigns/list")
        os.environ["WEBENGAGE_LICENSE_CODE"] = "lic"
        os.environ["WEBENGAGE_API_KEY"] = "wk"
        w = ent.enterprise_build_request("webengage", "/campaigns")
        self.assertIn("api.webengage.com/v1/accounts/lic/campaigns", w["url"])

    def test_contact_center_services(self):
        os.environ["AIRCALL_API_ID"] = "aid"
        os.environ["AIRCALL_API_TOKEN"] = "atok"
        a = ent.enterprise_build_request("aircall", "/calls")
        self.assertEqual(a["auth"], ("aid", "atok"))
        self.assertIn("api.aircall.io/v1/calls", a["url"])
        os.environ["DIALPAD_API_KEY"] = "dk"
        d = ent.enterprise_build_request("dialpad", "/users")
        self.assertEqual(d["headers"]["Authorization"], "Bearer dk")
        os.environ["GENESYS_REGION"] = "mypurecloud.de"
        os.environ["GENESYS_ACCESS_TOKEN"] = "gk"
        g = ent.enterprise_build_request("genesys", "/users/me")
        self.assertEqual(g["url"], "https://api.mypurecloud.de/api/v2/users/me")
        os.environ["VICIDIAL_URL"] = "https://dialer.example"
        os.environ["VICIDIAL_USER"] = "6666"
        os.environ["VICIDIAL_PASSWORD"] = "pw"
        v = ent.enterprise_build_request("vicidial", "")
        self.assertIn("dialer.example/vicidial/non_agent_api.php?", v["url"])
        self.assertIn("user=6666", v["url"])
        self.assertIn("user=6666", v["url"])


class SurveyJsTests(unittest.TestCase):
    def test_valid_survey(self):
        survey = {"pages": [{"name": "page1", "elements": [
            {"type": "text", "name": "q1"},
            {"type": "radiogroup", "name": "q2", "choices": ["a", "b"]}]}]}
        out = ent.surveyjs_validate(survey)
        self.assertTrue(out["ok"])
        self.assertTrue(out["valid"], out)
        self.assertEqual(out["element_count"], 2)

    def test_invalid_survey(self):
        out = ent.surveyjs_validate({"pages": [{"name": "p1", "elements": [
            {"type": "radiogroup", "name": "q2", "choices": []}]}]})
        self.assertFalse(out["valid"])
        self.assertTrue(out["errors"])
        out2 = ent.surveyjs_validate({"foo": 1})
        self.assertFalse(out2["valid"])


class GuardTests(_EnvMixin):
    def test_missing_credentials(self):
        self.assertIn("ONET_USERNAME", ent.enterprise_build_request("onet", "/online/search")["error"])
        self.assertIn("AFFINDA_API_KEY", ent.enterprise_build_request("affinda", "/documents")["error"])
        self.assertIn("COUPA_INSTANCE", ent.enterprise_build_request("coupa", "/invoices")["error"])
        self.assertIn("LIMESURVEY_URL", ent.enterprise_build_request("limesurvey", "list_surveys")["error"])
        self.assertIn("VICIDIAL_URL", ent.enterprise_build_request("vicidial", "")["error"])

    def test_unknown_service(self):
        out = ent.enterprise_build_request("nope", "/x")
        self.assertFalse(out["ok"])
        self.assertIn("unknown service", out["error"])

    def test_production_gate(self):
        os.environ["ITERABLE_API_KEY"] = "ik"
        os.environ["ENTERPRISE_ENV"] = "production"
        out = ent.enterprise_build_request("iterable", "/campaigns")
        self.assertFalse(out["ok"])
        self.assertIn("Tier 3", out["error"])
        os.environ["ENTERPRISE_ALLOW_LIVE"] = "1"
        self.assertTrue(ent.enterprise_build_request("iterable", "/campaigns")["ok"])

    def test_write_gate(self):
        os.environ["UNGM_SEARCH_URL"] = "https://www.ungm.org/Public/Notice/Search"
        out = ent.enterprise_build_request("ungm", "", method="POST", body={"Keyword": "x"})
        self.assertFalse(out["ok"])
        self.assertIn("ENTERPRISE_ALLOW_WRITE", out["error"])

    def test_boto_requires_aws_creds(self):
        out = ent.ses_list_identities()
        self.assertFalse(out["ok"])
        self.assertIn("AWS_ACCESS_KEY_ID", out["error"])
        out2 = ent.connect_list_instances()
        self.assertFalse(out2["ok"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
