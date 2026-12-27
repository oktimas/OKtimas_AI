# -*- coding: utf-8 -*-
from __future__ import annotations
import os, shutil, tempfile, unittest, json
_TMP = tempfile.mkdtemp(prefix="oauth_hub_test_")
os.environ["OKTIMAS_OAUTH_HUB_DIR"] = _TMP
from brain import oauth_hub_layer as oh  # noqa: E402

class OAuthHubTests(unittest.TestCase):
    def setUp(self):
        oh.clean("CLEAN ALL")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(_TMP, ignore_errors=True)

    def test_check(self):
        r = oh.tool_oauth_hub("check")
        self.assertTrue(r["ok"])
        self.assertIn("Nango", r["upstream"])

    def test_provider_add_confirm_gate(self):
        r = oh.tool_oauth_hub("provider_add", provider="github", confirm="no")
        self.assertFalse(r["ok"])
        r = oh.tool_oauth_hub("provider_add", provider="github", confirm="CONFIRM", scopes="repo,user")
        self.assertTrue(r["ok"])
        self.assertEqual(r["provider"]["scopes"], ["repo", "user"])

    def test_provider_list(self):
        oh.provider_add("github", confirm="CONFIRM")
        oh.provider_add("slack", confirm="CONFIRM")
        r = oh.tool_oauth_hub("provider_list")
        self.assertEqual(r["count"], 2)

    def test_connect_and_list(self):
        oh.provider_add("github", confirm="CONFIRM")
        r = oh.tool_oauth_hub("connect", provider="github", connection_id="c1", status="active", confirm="CONFIRM")
        self.assertTrue(r["ok"])
        r = oh.tool_oauth_hub("list_connections", provider="github")
        self.assertEqual(r["count"], 1)
        self.assertEqual(r["connections"][0]["status"], "active")

    def test_secret_redacted_in_metadata(self):
        oh.provider_add("github", confirm="CONFIRM")
        r = oh.connect("github", "c2", "active", {"access_token": "secret12345678", "team": "ok"}, "CONFIRM")
        self.assertEqual(r["connection"]["metadata"]["access_token"], "***MASKED***")
        self.assertEqual(r["connection"]["metadata"]["team"], "ok")

    def test_set_status(self):
        oh.provider_add("github", confirm="CONFIRM")
        oh.connect("github", "c1", "pending", confirm="CONFIRM")
        r = oh.tool_oauth_hub("set_status", connection_id="c1", status="active", confirm="CONFIRM")
        self.assertEqual(r["connection"]["status"], "active")

    def test_disconnect(self):
        oh.provider_add("github", confirm="CONFIRM")
        oh.connect("github", "c1", "active", confirm="CONFIRM")
        r = oh.tool_oauth_hub("disconnect", connection_id="c1", confirm="CONFIRM")
        self.assertTrue(r["ok"])
        self.assertEqual(oh.list_connections()["count"], 0)

    def test_bad_status(self):
        oh.provider_add("github", confirm="CONFIRM")
        r = oh.tool_oauth_hub("connect", provider="github", connection_id="c1", status="boom", confirm="CONFIRM")
        self.assertFalse(r["ok"])

    def test_events_redacted(self):
        oh._audit("token", "Bearer abcdefghijklmnop")
        self.assertNotIn("abcdefghijklmnop", str(oh.events(10)))

    def test_stats_clean(self):
        self.assertTrue(oh.stats()["ok"])
        self.assertFalse(oh.clean("no")["ok"])
        self.assertTrue(oh.clean("CLEAN ALL")["ok"])

    def test_dispatcher_never_raises(self):
        self.assertFalse(oh.tool_oauth_hub("bogus")["ok"])

    def test_command_handler(self):
        out = oh.handle_oauth_hub_command("oauth_hub check")
        self.assertTrue(json.loads(out)["ok"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
