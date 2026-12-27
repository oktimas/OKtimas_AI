"""Batch-14 deep REST clients — offline contract tests (no network)."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import repo_client_engine as engine  # noqa: E402
from brain import repo14_services as services  # noqa: E402


def _load():
    mods = []
    for name in services.adapter_modules():
        mod = __import__("brain." + name, fromlist=["SERVICE"])
        mods.append((name, mod))
    return mods


MODULES = _load()


class ClientContractTests(unittest.TestCase):
    def test_at_least_twenty_deep_clients(self):
        self.assertGreaterEqual(len(MODULES), 20, [m[0] for m in MODULES])

    def test_every_client_has_info_plan_and_tools(self):
        for name, mod in MODULES:
            with self.subTest(module=name):
                info = mod.info()
                if mod.SERVICE.get("kind") == "library":
                    # library layer: koi endpoint/auth nahi hota — package facts
                    for key in ("number", "name", "repo", "license",
                                "ecosystem", "package", "approval_required"):
                        self.assertIn(key, info)
                    self.assertFalse(info["approval_required"] is None)
                    self.assertFalse(info["upstream_code_copied"])
                    plan = mod.plan()
                    self.assertTrue(plan["ok"])
                    self.assertFalse(plan["network_required"])
                    slug = mod.SERVICE["name"]
                    for suffix in ("lib_info", "lib_plan", "lib_probe"):
                        self.assertIn("%s_%s" % (slug, suffix), mod.TOOLS)
                    continue
                for key in ("number", "name", "repo", "license", "auth",
                            "base_url", "docs", "approval_required"):
                    self.assertIn(key, info)
                self.assertFalse(info["approval_required"] is None)
                self.assertFalse(info["upstream_code_copied"])
                plan = mod.plan()
                self.assertTrue(plan["ok"])
                if mod.SERVICE.get("kind") == "local":
                    # local adapters: koi endpoint nahi, local operations hain
                    self.assertEqual(plan["operations"],
                                     sorted(mod.SERVICE["operations"]))
                    self.assertFalse(plan["network_required"])
                else:
                    self.assertGreater(plan["endpoint_count"], 0)
                    self.assertEqual(plan["actions"],
                                     sorted(mod.SERVICE["endpoints"]))
                # har adapter me chaar standard tools lazmi hain; adapter apne
                # domain tools bhi add kar sakta hai (superset allowed)
                self.assertTrue(
                    {"%s_api_plan" % mod.SERVICE["name"],
                     "%s_api_request" % mod.SERVICE["name"],
                     "%s_api_call" % mod.SERVICE["name"],
                     "%s_api_info" % mod.SERVICE["name"]} <= set(mod.TOOLS),
                    sorted(mod.TOOLS))

    def test_read_endpoint_builds_a_url(self):
        for name, mod in MODULES:
            svc = mod.SERVICE
            if svc.get("kind") in ("local", "library"):
                continue          # koi HTTP endpoint nahi (local/library layer)
            read = next((k for k, v in svc["endpoints"].items()
                         if not v.get("write") and "{" not in v["path"]), None)
            if read is None:
                continue
            with self.subTest(module=name, action=read):
                kw = {}
                if svc["auth"] == "basic":
                    kw = {"username": "u", "password": "p"}
                elif svc["auth"] != "none":
                    kw = {"token": "dummy-token-1234"}
                out = engine.build_request(svc, read, **kw)
                self.assertTrue(out["ok"], out)
                self.assertTrue(out["request"]["url"].startswith(
                    svc["base_url"].rstrip("/")), out["request"]["url"])
                # Some APIs answer reads with POST (GraphQL, restSearch, JSON-RPC).
                self.assertEqual(out["request"]["method"],
                                 svc["endpoints"][read].get("method", "GET").upper())

    def test_missing_credentials_are_refused(self):
        for name, mod in MODULES:
            svc = mod.SERVICE
            if svc["auth"] == "none" or svc.get("kind") == "local":
                continue
            action = next(iter(svc["endpoints"]))
            with self.subTest(module=name):
                out = engine.build_request(svc, action)
                self.assertFalse(out["ok"])

    def test_write_endpoints_are_flagged(self):
        checked = 0
        for name, mod in MODULES:
            svc = mod.SERVICE
            if svc.get("kind") == "library":
                continue
            if svc.get("kind") == "local":
                for action, op in (svc.get("operations") or {}).items():
                    if not op.get("write"):
                        continue
                    with self.subTest(module=name, action=action):
                        out = mod.request_plan(action, path="~/probe-target.txt")
                        self.assertTrue(out["write"], out)
                continue
            for action, ep in svc["endpoints"].items():
                if not ep.get("write"):
                    continue
                kw = {"username": "u", "password": "p"} if svc["auth"] == "basic" else (
                    {} if svc["auth"] == "none" else {"token": "k"})
                out = engine.build_request(svc, action, body={"x": 1}, **kw)
                if not out["ok"]:
                    continue
                with self.subTest(module=name, action=action):
                    self.assertTrue(out["request"]["write"])
                    self.assertIn(out["request"]["method"],
                                  ("POST", "PUT", "PATCH", "DELETE"))
                checked += 1
        self.assertGreater(checked, 10)

    def test_unknown_action_lists_actions(self):
        for name, mod in MODULES:
            with self.subTest(module=name):
                out = mod.request_plan("definitely-not-an-action")
                self.assertFalse(out["ok"])
                self.assertIn("actions", out)

    def test_call_requires_approval(self):
        for name, mod in MODULES:
            kind = mod.SERVICE.get("kind")
            if kind == "library":
                continue      # library layer approval nahi maangta (koi side effect nahi)
            actions = (mod.SERVICE.get("operations") if kind == "local"
                       else mod.SERVICE["endpoints"])
            with self.subTest(module=name):
                with self.assertRaises(PermissionError):
                    mod.call(next(iter(actions)))


class AuthStyleTests(unittest.TestCase):
    def test_redmine_uses_api_key_header(self):
        from brain import repo14_059_redmine as m
        out = engine.build_request(m.SERVICE, "issues", token="abc")
        self.assertEqual(out["request"]["headers"]["X-Redmine-API-Key"], "abc")

    def test_ctfd_prefixes_token(self):
        from brain import repo14_461_ctfd as m
        out = engine.build_request(m.SERVICE, "challenges", token="abc")
        self.assertEqual(out["request"]["headers"]["Authorization"], "Token abc")

    def test_dolibarr_uses_query_key(self):
        from brain import repo14_074_dolibarr as m
        out = engine.build_request(m.SERVICE, "invoices", token="secret")
        self.assertIn("DOLAPIKEY=secret", out["request"]["url"])

    def test_nextcloud_deck_sends_ocs_header(self):
        from brain import repo14_146_nextcloud_deck as m
        out = engine.build_request(m.SERVICE, "boards", username="u", password="p")
        self.assertEqual(out["request"]["headers"]["OCS-APIRequest"], "true")

    def test_etherpad_uses_apikey_param(self):
        from brain import repo14_204_etherpad as m
        out = engine.build_request(m.SERVICE, "list_pads", token="padkey")
        self.assertIn("apikey=padkey", out["request"]["url"])

    def test_misp_raw_key_header(self):
        from brain import repo14_472_misp as m
        out = engine.build_request(m.SERVICE, "events", token="miskey")
        self.assertEqual(out["request"]["headers"]["Authorization"], "miskey")


if __name__ == "__main__":
    unittest.main()
