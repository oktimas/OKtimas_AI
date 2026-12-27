# -*- coding: utf-8 -*-
"""Toggl adapters (#20 Toggl Desktop, #21 Toggl Button) — offline contract tests.

Dono ek hi Toggl v9 spec (brain/toggl_api.py) use karte hain; yahan sirf request
building, auth style aur safety gates check hote hain (koi network nahi).
"""
from __future__ import annotations

import base64
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import repo14_020_toggldesktop as desktop  # noqa: E402
from brain import repo14_021_toggl_button as button  # noqa: E402
from brain import repo_client_engine as engine  # noqa: E402
from brain import toggl_api  # noqa: E402


class TogglAuthTests(unittest.TestCase):
    def test_basic_auth_uses_token_as_username(self):
        out = engine.build_request(desktop.SERVICE, "me",
                                   username="tok-123", password="api_token")
        self.assertTrue(out["ok"], out)
        expected = "Basic " + base64.b64encode(b"tok-123:api_token").decode("ascii")
        self.assertEqual(out["request"]["headers"]["Authorization"], expected)

    def test_missing_credentials_are_refused(self):
        out = engine.build_request(desktop.SERVICE, "me")
        self.assertFalse(out["ok"])
        self.assertIn("username+password required", out["error"])

    def test_secret_is_only_in_base64_header(self):
        out = engine.build_request(desktop.SERVICE, "me",
                                   username="tok-123", password="api_token")
        headers = json.dumps(out["request"]["headers"])
        # plaintext secret kabhi nahi; sirf base64 blob
        self.assertNotIn("tok-123:api_token", headers)
        self.assertIn("Basic ", headers)
        self.assertFalse(out["token_present"])      # basic auth me token nahi, password


class TogglEndpointTests(unittest.TestCase):
    def test_shared_spec_is_identical_for_both_repos(self):
        self.assertEqual(sorted(desktop.SERVICE["endpoints"]),
                         sorted(button.SERVICE["endpoints"]))
        self.assertEqual(sorted(desktop.SERVICE["endpoints"]),
                         sorted(toggl_api.endpoints()))

    def test_service_names_are_distinct(self):
        self.assertEqual(desktop.SERVICE["name"], "toggldesktop")
        self.assertEqual(button.SERVICE["name"], "toggl_button")
        self.assertNotEqual(set(desktop.TOOLS), set(button.TOOLS))

    def test_time_entries_url_has_date_range(self):
        out = engine.build_request(desktop.SERVICE, "time_entries",
                                   username="tok", password="api_token")
        self.assertTrue(out["ok"], out)
        url = out["request"]["url"]
        self.assertTrue(url.startswith("https://api.toggl.com/api/v9/me/time_entries"), url)
        self.assertIn("start_date=", url)

    def test_write_verbs_are_flagged(self):
        plan = desktop.plan()
        self.assertIn("create_time_entry", plan["writes"])
        self.assertIn("stop_time_entry", plan["writes"])
        self.assertIn("delete_time_entry", plan["writes"])
        self.assertIn("me", plan["reads"])
        self.assertIn("time_entries", plan["reads"])

    def test_workspace_path_substitution(self):
        out = engine.build_request(desktop.SERVICE, "workspace_projects",
                                   params={"workspace_id": 42},
                                   username="tok", password="api_token")
        self.assertTrue(out["ok"], out)
        self.assertTrue(out["request"]["url"].endswith("/workspaces/42/projects"),
                        out["request"]["url"])


class TogglSafetyTests(unittest.TestCase):
    def test_no_call_without_approval(self):
        for mod in (desktop, button):
            with self.subTest(service=mod.SERVICE["name"]):
                with self.assertRaises(PermissionError):
                    mod.call("me")

    def test_info_states_licences(self):
        self.assertEqual(desktop.info()["license"], "BSD-3-Clause")
        self.assertEqual(button.info()["license"], "Apache-2.0")
        self.assertFalse(desktop.info()["upstream_code_copied"])
        self.assertFalse(button.info()["upstream_code_copied"])


if __name__ == "__main__":
    unittest.main()
