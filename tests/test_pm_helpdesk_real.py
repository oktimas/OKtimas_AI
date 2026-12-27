"""Real PM/helpdesk platforms tests (offline — no network calls)."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import pm_helpdesk_integration as pm  # noqa: E402

_ENV_KEYS = ("REDMINE_URL", "REDMINE_API_KEY", "OPENPROJECT_URL", "OPENPROJECT_API_KEY",
             "TAIGA_URL", "TAIGA_AUTH_TOKEN", "WEKAN_URL", "WEKAN_API_TOKEN",
             "KANBOARD_URL", "KANBOARD_API_TOKEN", "KANBOARD_USERNAME",
             "ZAMMAD_URL", "ZAMMAD_API_TOKEN", "PM_ENV", "PM_ALLOW_LIVE", "PM_ALLOW_WRITE")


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
        info = pm.pm_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(set(info["platforms"]),
                         {"redmine", "openproject", "taiga", "wekan", "kanboard", "zammad"})
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(pm, cap, None)), cap)


class BuilderTests(_EnvMixin):
    def setUp(self):
        super().setUp()
        os.environ["REDMINE_URL"] = "https://redmine.example"
        os.environ["REDMINE_API_KEY"] = "rm-key"
        os.environ["OPENPROJECT_URL"] = "https://op.example"
        os.environ["OPENPROJECT_API_KEY"] = "op-key"
        os.environ["TAIGA_URL"] = "https://taiga.example"
        os.environ["TAIGA_AUTH_TOKEN"] = "tg-key"
        os.environ["WEKAN_URL"] = "https://wekan.example"
        os.environ["WEKAN_API_TOKEN"] = "wk-key"
        os.environ["KANBOARD_URL"] = "https://kb.example"
        os.environ["KANBOARD_API_TOKEN"] = "kb-key"
        os.environ["ZAMMAD_URL"] = "https://zm.example"
        os.environ["ZAMMAD_API_TOKEN"] = "zm-key"

    def test_redmine_header(self):
        out = pm.pm_build_request("redmine", "GET", "/issues.json", params={"limit": 5})
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["headers"]["X-Redmine-API-Key"], "rm-key")
        self.assertEqual(out["url"], "https://redmine.example/issues.json?limit=5")

    def test_openproject_basic_auth(self):
        out = pm.pm_build_request("openproject", "GET", "/api/v3/projects")
        self.assertEqual(out["auth"], {"username": "apikey", "password": "op-key"})

    def test_taiga_wekan_bearer(self):
        self.assertEqual(pm.pm_build_request("taiga", "GET", "/api/v1/projects")["headers"]["Authorization"],
                         "Bearer tg-key")
        self.assertEqual(pm.pm_build_request("wekan", "GET", "/api/boards")["headers"]["Authorization"],
                         "Bearer wk-key")

    def test_zammad_token_header(self):
        out = pm.pm_build_request("zammad", "GET", "/api/v1/tickets")
        self.assertEqual(out["headers"]["Authorization"], "Token token=zm-key")

    def test_kanboard_rpc_body(self):
        out = pm.pm_build_request("kanboard", "POST", "/jsonrpc.php",
                                  body={"jsonrpc": "2.0", "method": "getAllProjects", "id": 1, "params": {}})
        self.assertEqual(out["auth"], {"username": "jsonrpc", "password": "kb-key"})
        self.assertIn("getAllProjects", out["body"])


class GuardTests(_EnvMixin):
    def test_unknown_platform(self):
        self.assertIn("unknown platform", pm.pm_build_request("nope", "GET", "/x")["error"])

    def test_missing_credentials(self):
        self.assertIn("REDMINE_URL", pm.redmine_list_issues()["error"])
        self.assertIn("ZAMMAD_URL", pm.zammad_list_tickets()["error"])

    def test_production_gate(self):
        os.environ["REDMINE_URL"] = "https://redmine.example"
        os.environ["REDMINE_API_KEY"] = "k"
        os.environ["PM_ENV"] = "production"
        out = pm.redmine_list_issues()
        self.assertFalse(out["ok"])
        self.assertIn("Tier 3", out["error"])
        os.environ["PM_ALLOW_LIVE"] = "1"
        self.assertTrue(pm.pm_build_request("redmine", "GET", "/issues.json")["ok"])

    def test_write_gate(self):
        os.environ["REDMINE_URL"] = "https://redmine.example"
        os.environ["REDMINE_API_KEY"] = "k"
        out = pm.redmine_create_issue({"subject": "test"})
        self.assertFalse(out["ok"])
        self.assertIn("PM_ALLOW_WRITE", out["error"])
        os.environ["ZAMMAD_URL"] = "https://zm.example"
        os.environ["ZAMMAD_API_TOKEN"] = "k"
        self.assertIn("PM_ALLOW_WRITE", pm.zammad_create_ticket({"title": "x"})["error"])

    def test_input_guards(self):
        self.assertIn("issue_id", pm.redmine_get_issue("")["error"])
        self.assertIn("work_package_id", pm.openproject_get_work_package("")["error"])
        self.assertIn("board_id", pm.wekan_list_lists("")["error"])
        self.assertIn("project_id", pm.kanboard_get_board("")["error"])
        self.assertIn("ticket_id", pm.zammad_get_ticket("")["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
