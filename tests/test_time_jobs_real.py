"""Real time-tracking / job-board API tests (offline — no network calls)."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import time_jobs_integration as tj  # noqa: E402

_ENV_KEYS = ("TOGGL_API_TOKEN", "CLOCKIFY_API_KEY", "HARVEST_ACCESS_TOKEN",
             "HARVEST_ACCOUNT_ID", "GREENHOUSE_BOARD_TOKEN", "LEVER_SITE")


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
        info = tj.time_jobs_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(set(info["apis"]),
                         {"toggl", "clockify", "harvest", "greenhouse", "lever"})
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(tj, cap, None)), cap)


class BuilderTests(_EnvMixin):
    def test_toggl_basic_auth(self):
        os.environ["TOGGL_API_TOKEN"] = "tg-token"
        out = tj.time_jobs_build_request("toggl", "/me")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["auth"], {"username": "tg-token", "password": "api_token"})
        self.assertEqual(out["url"], "https://api.toggl.com/api/v9/me")

    def test_clockify_header(self):
        os.environ["CLOCKIFY_API_KEY"] = "ck-key"
        out = tj.time_jobs_build_request("clockify", "/user")
        self.assertEqual(out["headers"]["X-Api-Key"], "ck-key")

    def test_harvest_headers(self):
        os.environ["HARVEST_ACCESS_TOKEN"] = "hv-token"
        os.environ["HARVEST_ACCOUNT_ID"] = "12345"
        out = tj.time_jobs_build_request("harvest", "/users/me")
        self.assertEqual(out["headers"]["Authorization"], "Bearer hv-token")
        self.assertEqual(out["headers"]["Harvest-Account-Id"], "12345")

    def test_greenhouse_and_lever_public(self):
        out = tj.time_jobs_build_request("greenhouse", "/boards/acme/jobs")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["url"], "https://boards-api.greenhouse.io/v1/boards/acme/jobs")
        out2 = tj.time_jobs_build_request("lever", "/postings/acme",
                                          params={"mode": "json", "limit": 5})
        self.assertIn("api.lever.co/v0/postings/acme?", out2["url"])
        self.assertIn("mode=json", out2["url"])


class GuardTests(_EnvMixin):
    def test_unknown_platform(self):
        self.assertIn("unknown platform", tj.time_jobs_build_request("nope", "/x")["error"])

    def test_missing_tokens(self):
        self.assertIn("TOGGL_API_TOKEN", tj.toggl_me()["error"])
        self.assertIn("CLOCKIFY_API_KEY", tj.clockify_user()["error"])
        self.assertIn("HARVEST_ACCESS_TOKEN", tj.harvest_me()["error"])

    def test_public_boards_need_tokens(self):
        self.assertIn("board_token", tj.greenhouse_jobs()["error"])
        self.assertIn("site", tj.lever_postings()["error"])

    def test_input_guards(self):
        self.assertIn("workspace_id", tj.toggl_projects("")["error"])
        self.assertIn("workspace_id", tj.clockify_projects("")["error"])
        self.assertIn("board_token", tj.greenhouse_job("", "1")["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
