"""Batch-14 deep service adapters — offline tests (no network required)."""

from __future__ import annotations

import json
import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import repo_client_engine as engine  # noqa: E402
from brain import repo14_001_kimai as kimai  # noqa: E402
from brain import repo14_004_activitywatch as aw  # noqa: E402
from brain import repo14_161_vikunja as vikunja  # noqa: E402
from brain import repo14_170_kanboard as kanboard  # noqa: E402
from brain import repo14_services as services  # noqa: E402


class BuildRequestTests(unittest.TestCase):
    def test_kimai_timesheets_url_and_auth(self):
        out = engine.build_request(kimai.SERVICE, "timesheets", token="tok123")
        self.assertTrue(out["ok"], out)
        req = out["request"]
        self.assertEqual(req["method"], "GET")
        self.assertTrue(req["url"].startswith("http://localhost:8001/api/timesheets"))
        self.assertIn("user=current", req["url"])
        self.assertEqual(req["headers"]["Authorization"], "Bearer tok123")
        self.assertFalse(req["write"])

    def test_missing_token_is_refused(self):
        out = engine.build_request(kimai.SERVICE, "timesheets")
        self.assertFalse(out["ok"])
        self.assertIn("token", out["error"])

    def test_path_parameter_is_substituted(self):
        out = engine.build_request(kimai.SERVICE, "timesheet",
                                   params={"id": 7}, token="t")
        self.assertTrue(out["ok"], out)
        self.assertTrue(out["request"]["url"].endswith("/timesheets/7"), out)

    def test_write_endpoint_is_flagged(self):
        out = engine.build_request(kimai.SERVICE, "start_timesheet",
                                   body={"begin": "2026-12-07T09:00:00"},
                                   token="t")
        self.assertTrue(out["ok"], out)
        self.assertTrue(out["request"]["write"])
        self.assertEqual(out["request"]["method"], "POST")
        self.assertIn(b"2026-12-07", out["request"]["body"])

    def test_activitywatch_needs_no_auth(self):
        out = engine.build_request(aw.SERVICE, "buckets")
        self.assertTrue(out["ok"], out)
        self.assertNotIn("Authorization", out["request"]["headers"])
        self.assertTrue(out["request"]["url"].endswith("/api/0/buckets/"))

    def test_unknown_action_lists_actions(self):
        out = engine.build_request(kimai.SERVICE, "nope", token="t")
        self.assertFalse(out["ok"])
        self.assertIn("timesheets", out["actions"])


class ApprovalGateTests(unittest.TestCase):
    def test_call_without_approval_raises_and_sends_nothing(self):
        with mock.patch.object(engine, "execute") as send:
            with self.assertRaises(PermissionError):
                kimai.call("version", approved=False, token="t")
            send.assert_not_called()

    def test_approved_call_uses_engine_execute(self):
        fake = {"ok": True, "status": 200, "json": {"version": "2.30.0"}}
        with mock.patch.object(engine, "execute", return_value=dict(fake)) as send:
            out = kimai.call("version", approved=True, token="t")
            send.assert_called_once()
        self.assertTrue(out["ok"])
        self.assertEqual(out["json"]["version"], "2.30.0")

    def test_unreachable_host_returns_error_not_exception(self):
        out = engine.call_approved(kimai.SERVICE, "version", approved=True,
                                   base_url="http://127.0.0.1:9", token="t",
                                   timeout=3)
        self.assertFalse(out["ok"])
        self.assertIn("error", out)


class JsonRpcTests(unittest.TestCase):
    def test_kanboard_wraps_body_in_jsonrpc2_envelope(self):
        out = engine.build_request(kanboard.SERVICE, "createTask",
                                   body={"title": "API example", "project_id": 1},
                                   username="jsonrpc", password="tok")
        self.assertTrue(out["ok"], out)
        req = out["request"]
        self.assertEqual(req["method"], "POST")
        self.assertTrue(req["url"].endswith("/jsonrpc.php"))
        payload = json.loads(req["body"].decode("utf-8"))
        self.assertEqual(payload["jsonrpc"], "2.0")
        self.assertEqual(payload["method"], "createTask")
        self.assertEqual(payload["params"]["title"], "API example")
        self.assertTrue(req["headers"]["Authorization"].startswith("Basic "))

    def test_kanboard_basic_auth_required(self):
        out = engine.build_request(kanboard.SERVICE, "getTask",
                                   body={"task_id": 1})
        self.assertFalse(out["ok"])
        self.assertIn("username", out["error"])

    def test_kanboard_write_flags(self):
        plan = kanboard.plan()
        self.assertIn("createTask", plan["writes"])
        self.assertIn("getTask", plan["reads"])


class VikunjaTests(unittest.TestCase):
    def test_project_tasks_path_parameter(self):
        out = engine.build_request(vikunja.SERVICE, "project_tasks",
                                   params={"project": 5}, token="jwt")
        self.assertTrue(out["ok"], out)
        self.assertTrue(out["request"]["url"].endswith("/api/v1/projects/5/tasks"), out)

    def test_agpl_is_declared(self):
        info = vikunja.info()
        self.assertEqual(info["license"], "AGPL-3.0-or-later")
        self.assertFalse(info["upstream_code_copied"])
        self.assertFalse(info["upstream_code_linked"])


class PlanAndInfoTests(unittest.TestCase):
    def test_plans_split_reads_and_writes(self):
        plan = kimai.plan()
        self.assertTrue(plan["ok"])
        self.assertIn("version", plan["reads"])
        self.assertIn("start_timesheet", plan["writes"])
        self.assertEqual(plan["license"], "AGPL-3.0-or-later")

    def test_info_is_honest_about_licence_and_copying(self):
        info = kimai.info()
        self.assertEqual(info["license"], "AGPL-3.0-or-later")
        self.assertFalse(info["upstream_code_copied"])
        self.assertTrue(info["approval_required"])
        self.assertEqual(aw.info()["license"], "MPL-2.0")

    def test_service_discovery_lists_adapters(self):
        mods = services.adapter_modules()
        self.assertIn("repo14_001_kimai", mods)
        self.assertIn("repo14_004_activitywatch", mods)
        self.assertIn("repo14_161_vikunja", mods)
        self.assertIn("repo14_170_kanboard", mods)
        st = services.status()
        self.assertGreaterEqual(st["adapters"], 4)


class LicenceAuditTests(unittest.TestCase):
    """Every adapter's declared licence must match the on-disk audit record."""

    def test_declared_licences_match_audit_file(self):
        import json as _json
        audit_path = os.path.join(ROOT, "brain", "data", "batch14_license_check.jsonl")
        if not os.path.exists(audit_path):
            self.skipTest("licence audit not generated yet")
        audit = {}
        for line in open(audit_path, encoding="utf-8"):
            rec = _json.loads(line)
            audit[rec["path"].lower()] = rec["spdx"]
        problems = []
        for name in services.adapter_modules():
            mod = __import__("brain." + name, fromlist=["SERVICE"])
            svc = mod.SERVICE
            path = svc.get("upstream", "").split("github.com/", 1)[-1].lower()
            declared = svc.get("license") or ""
            audited = audit.get(path)
            if not audited:
                continue
            # "unverified" ek imaandaar iqraar hai (audit ke no_license_file/
            # unrecognised ke barabar) — us par mismatch ka ilzaam nahi.
            if declared.lower().startswith("unverified"):
                continue
            if not declared.lower().startswith(audited.lower()[:7]):
                problems.append((name, declared, audited))
        self.assertEqual(problems, [], "licence mismatch vs audit: %s" % problems)


class SolidtimeTests(unittest.TestCase):
    def test_org_time_entries_path_parameters(self):
        from brain import repo14_002_solidtime as solidtime
        out = engine.build_request(solidtime.SERVICE, "time_entries",
                                   params={"organization": "org-1"}, token="jwt")
        self.assertTrue(out["ok"], out)
        self.assertTrue(out["request"]["url"].endswith(
            "/api/v1/organization/org-1/time-entries"), out)

    def test_write_verbs_are_flagged(self):
        from brain import repo14_002_solidtime as solidtime
        plan = solidtime.plan()
        self.assertIn("create_time_entry", plan["writes"])
        self.assertIn("projects", plan["reads"])


class RegistryTests(unittest.TestCase):
    def test_adapter_tools_registered(self):
        from brain.tool_registry import TOOLS
        for key in ("kimai_api_plan", "kimai_api_request", "kimai_api_call",
                    "kimai_api_info", "activitywatch_api_plan",
                    "vikunja_api_plan", "kanboard_api_request",
                    "repo14_services_status"):
            self.assertIn(key, TOOLS)
        self.assertTrue(TOOLS["kimai_api_plan"]["func"]()["ok"])
        self.assertGreaterEqual(
            TOOLS["repo14_services_status"]["func"]()["adapters"], 4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
