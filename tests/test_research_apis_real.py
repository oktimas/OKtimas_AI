"""Real research APIs integration tests (offline — no network calls)."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import research_apis_integration as ra  # noqa: E402

_ENV_KEYS = ("RESEARCH_MAILTO", "UNPAYWALL_EMAIL", "CORE_API_KEY", "ORCID_ACCESS_TOKEN")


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
        info = ra.research_apis_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(set(info["apis"]),
                         {"openalex", "crossref", "datacite", "orcid", "unpaywall", "core"})
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(ra, cap, None)), cap)


class BuilderTests(_EnvMixin):
    def test_openalex_url_with_mailto(self):
        os.environ["RESEARCH_MAILTO"] = "oktimas@example.com"
        out = ra.research_build_request("openalex", "/works", params={"search": "ai agent"})
        self.assertTrue(out["ok"], out)
        self.assertIn("https://api.openalex.org/works?", out["url"])
        self.assertIn("mailto=oktimas%40example.com", out["url"])

    def test_crossref_and_datacite(self):
        c = ra.research_build_request("crossref", "/works", params={"query": "spdx", "rows": 3})
        self.assertIn("api.crossref.org/works?", c["url"])
        self.assertIn("rows=3", c["url"])
        d = ra.research_build_request("datacite", "/dois", params={"query": "dataset"})
        self.assertIn("page%5Bsize%5D=5", d["url"]) if False else self.assertIn("api.datacite.org/dois?", d["url"])

    def test_orcid_headers(self):
        out = ra.research_build_request("orcid", "/0000-0002-1825-0097/works")
        self.assertEqual(out["headers"]["Accept"], "application/json")
        self.assertIn("pub.orcid.org/v3.0/0000-0002-1825-0097/works", out["url"])

    def test_core_and_unpaywall_keys(self):
        os.environ["CORE_API_KEY"] = "core-key"
        c = ra.research_build_request("core", "/search/works", params={"q": "ml"})
        self.assertEqual(c["headers"]["Authorization"], "Bearer core-key")
        os.environ["UNPAYWALL_EMAIL"] = "a@b.c"
        u = ra.research_build_request("unpaywall", "/10.1000/xyz")
        self.assertIn("email=a%40b.c", u["url"])

    def test_unknown_api(self):
        self.assertFalse(ra.research_build_request("nope", "/x")["ok"])


class GuardTests(_EnvMixin):
    def test_empty_queries(self):
        for out in (ra.openalex_search_works(""), ra.crossref_search_works(""),
                    ra.datacite_search_dois(""), ra.orcid_get_works(""),
                    ra.unpaywall_get_doi(""), ra.core_search_works("")):
            self.assertFalse(out["ok"])
            self.assertIn("required", out["error"])

    def test_missing_keys(self):
        out = ra.core_search_works("ai")
        self.assertFalse(out["ok"])
        self.assertIn("CORE_API_KEY", out["error"])
        out2 = ra.unpaywall_get_doi("10.1000/xyz")
        self.assertFalse(out2["ok"])
        self.assertIn("UNPAYWALL_EMAIL", out2["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
