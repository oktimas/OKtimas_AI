"""Real corporate/gov data API tests (offline — no network calls)."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import corp_data_integration as cd  # noqa: E402

_ENV_KEYS = ("OPENCORPORATES_API_TOKEN", "COMPANIES_HOUSE_API_KEY")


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
        info = cd.corp_data_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(set(info["sources"]),
                         {"opencorporates", "gleif", "companieshouse", "worldbank", "grantsgov"})
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(cd, cap, None)), cap)


class BuilderTests(_EnvMixin):
    def test_gleif_url(self):
        out = cd.corp_build_request("gleif", "/lei-records", params={"filter[fulltext]": "apple"})
        self.assertTrue(out["ok"], out)
        self.assertIn("api.gleif.org/api/v1/lei-records?", out["url"])
        self.assertIn("filter%5Bfulltext%5D=apple", out["url"])

    def test_opencorporates_token(self):
        os.environ["OPENCORPORATES_API_TOKEN"] = "tok-123"
        out = cd.corp_build_request("opencorporates", "/companies/search", params={"q": "acme"})
        self.assertIn("api_token=tok-123", out["url"])
        self.assertIn("q=acme", out["url"])

    def test_companieshouse_basic_auth(self):
        os.environ["COMPANIES_HOUSE_API_KEY"] = "ch-key"
        out = cd.corp_build_request("companieshouse", "/search/companies", params={"q": "acme"})
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["auth"], {"username": "ch-key", "password": ""})
        self.assertIn("api.company-information.service.gov.uk/search/companies?", out["url"])

    def test_worldbank_url(self):
        out = cd.corp_build_request("worldbank", "/country/US/indicator/NY.GDP.MKTP.CD",
                                    params={"format": "json", "per_page": 5})
        self.assertIn("api.worldbank.org/v2/country/US/indicator/NY.GDP.MKTP.CD?", out["url"])

    def test_grantsgov_post(self):
        out = cd.corp_build_request("grantsgov", "/search2", method="POST",
                                    body={"keyword": "health", "rows": 5})
        self.assertEqual(out["method"], "POST")
        self.assertIn("keyword", out["body"])


class GuardTests(_EnvMixin):
    def test_unknown_source(self):
        self.assertIn("unknown source", cd.corp_build_request("nope", "/x")["error"])

    def test_companieshouse_missing_key(self):
        out = cd.companieshouse_search("acme")
        self.assertFalse(out["ok"])
        self.assertIn("COMPANIES_HOUSE_API_KEY", out["error"])

    def test_empty_queries(self):
        for out in (cd.opencorporates_search_companies(""), cd.gleif_search_lei(""),
                    cd.companieshouse_search(""), cd.grantsgov_search(""),
                    cd.worldbank_indicator("", "NY.GDP.MKTP.CD")):
            self.assertFalse(out["ok"])
            self.assertIn("required", out["error"])

    def test_input_guards(self):
        self.assertIn("required", cd.gleif_get_lei("")["error"])
        self.assertIn("required", cd.opencorporates_get_company("", "1")["error"])
        self.assertIn("required", cd.companieshouse_get_company("")["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
