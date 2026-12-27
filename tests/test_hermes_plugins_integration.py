# -*- coding: utf-8 -*-
"""Tests for the Hermes plugins bridge (42-evey/hermes-plugins, MIT).

Covers manifest integrity, vendored skills + skill_hub discovery, registry
wiring (63 plugin tools + gateway), Tier-2 approval gates, real local plugin
execution in an isolated HERMES_HOME (goals, scheduler, session guard,
delegation scoring, telemetry), ctx.llm bridge with a fake backend (council),
and path-redirect safety.
"""
import json
import os
import shutil
import sys
import unittest
import uuid
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import hermes_plugins_integration as hp

REQUIRED_SKILLS = ("verify-before-done", "plan-before-building", "review-feedback",
                   "delegation-brief", "work-ledger", "safe-cleanup")


class HermesManifestTests(unittest.TestCase):
    def test_manifest_counts_and_licence(self):
        self.assertTrue(hp.is_available())
        m = hp._manifest()
        self.assertEqual(m["upstream"], "https://github.com/42-evey/hermes-plugins")
        self.assertEqual(m["license"], "MIT")
        self.assertEqual(m["plugin_count"], 33)
        self.assertEqual(m["tool_count"], 63)
        self.assertEqual(len(m["tools"]), 63)
        self.assertEqual(m["build_failures"], [])
        self.assertTrue(os.path.isfile(os.path.join(
            ROOT, "integrations", "hermes-plugins", "LICENSE")))
        for name, info in m["tools"].items():
            self.assertTrue(info["plugin"].startswith("evey-"), name)
            self.assertTrue(info["gated"], name)
        self.assertIn("evey_goals", m["tools"])
        self.assertEqual(m["tools"]["evey_goals"]["plugin"], "evey-goals")
        self.assertIn("council_decide", m["tools"])
        self.assertIn("web_research", m["tools"])

    def test_skills_installed_and_discoverable(self):
        for skill in REQUIRED_SKILLS:
            path = os.path.join(ROOT, "skills", skill, "SKILL.md")
            self.assertTrue(os.path.isfile(path), skill)
        from brain import skill_hub

        skill_hub.invalidate()
        hits = skill_hub.search("verify before done", limit=20)
        names = [str(h.get("name", "")).lower() for h in hits]
        self.assertIn("verify-before-done", names, names)
        hits2 = skill_hub.search("safe cleanup", limit=20)
        names2 = [str(h.get("name", "")).lower() for h in hits2]
        self.assertIn("safe-cleanup", names2, names2)


class HermesGatewayTests(unittest.TestCase):
    def test_info_plugins_tools_tool_skills(self):
        info = hp.hermes_run("info")
        self.assertTrue(info["ok"])
        self.assertEqual(info["plugin_count"], 33)
        self.assertEqual(info["tool_count"], 63)
        self.assertIn("verify-before-done", info["skills"])
        plugins = hp.hermes_run("plugins")
        self.assertEqual(plugins["count"], 33)
        tools = hp.hermes_run("tools")
        self.assertEqual(tools["count"], 63)
        self.assertTrue(any(t["name"] == "evey_goals" for t in tools["tools"]))
        one = hp.hermes_run("tool", name="council_decide")
        self.assertTrue(one["ok"])
        self.assertEqual(one["plugin"], "evey-council")
        self.assertIn("question", one["params"])
        self.assertEqual(hp.hermes_run("skills")["skills"][0]["installed"], True)
        self.assertFalse(hp.hermes_run("nope")["ok"])
        self.assertFalse(hp.hermes_run("tool", name="does_not_exist")["ok"])

    def test_approval_gate_blocks_plugin_execution(self):
        res = hp.call_tool("evey_goals", {"action": "list"}, approved=False)
        self.assertFalse(res["ok"])
        self.assertIn("approved=true", res["error"])
        res2 = hp.call_tool("unknown_tool_xyz", {}, approved=True)
        self.assertFalse(res2["ok"])
        self.assertIn("unknown hermes plugin tool", res2["error"])


class HermesRuntimeTests(unittest.TestCase):
    """Real plugin execution in an isolated project-local HERMES_HOME."""

    def setUp(self):
        self.home = os.path.join(ROOT, "data", "_hermes_test_" + uuid.uuid4().hex[:8])
        os.makedirs(self.home, exist_ok=True)
        self.env = mock.patch.dict(os.environ, {"OKTIMAS_HERMES_HOME": self.home})
        self.env.start()
        hp.configure_llm(None)
        hp.reset_cache()
        self.addCleanup(self._cleanup)

    def _cleanup(self):
        hp.configure_llm(None)
        hp.reset_cache()
        self.env.stop()
        shutil.rmtree(self.home, ignore_errors=True)

    def test_goals_crud_roundtrip_in_project_home(self):
        add = hp.call_tool("evey_goals", {"action": "add", "goal": "Finish OKTIMAS wave 5"},
                           approved=True)
        self.assertTrue(add["ok"], add)
        self.assertEqual(add["result"]["status"], "added")
        self.assertTrue(os.path.isfile(os.path.join(self.home, "goals.md")),
                        "goals.md must live in the project-local HERMES_HOME")

        listed = hp.call_tool("evey_goals", {"action": "list"}, approved=True)
        self.assertTrue(listed["ok"], listed)
        self.assertEqual(listed["result"]["active_count"], 1)
        self.assertIn("Finish OKTIMAS wave 5", listed["result"]["active"][0])

        done = hp.call_tool("evey_goals", {"action": "complete",
                                           "goal": "Finish OKTIMAS wave 5"}, approved=True)
        self.assertTrue(done["ok"], done)
        self.assertEqual(done["result"]["status"], "completed")
        after = hp.call_tool("evey_goals", {"action": "list"}, approved=True)
        self.assertEqual(after["result"]["active_count"], 0)
        self.assertEqual(after["result"]["completed_count"], 1)

    def test_scheduler_add_list_remove(self):
        add = hp.call_tool("schedule_add", {"title": "Review PR", "when": "tomorrow 10:00",
                                           "category": "task"}, approved=True)
        self.assertTrue(add["ok"], add)
        event_id = add["result"]["event"]["id"]
        self.assertTrue(os.path.isfile(os.path.join(self.home, "workspace", "manager",
                                                    "schedule.json")))
        listed = hp.call_tool("schedule_list", {}, approved=True)
        self.assertTrue(listed["ok"], listed)
        self.assertGreaterEqual(listed["result"]["count"], 1)
        removed = hp.call_tool("schedule_remove", {"event_id": event_id}, approved=True)
        self.assertTrue(removed["ok"], removed)
        self.assertEqual(removed["result"]["status"], "removed")

    def test_session_checkpoint_restore_redirected(self):
        cp = hp.call_tool("session_checkpoint", {"label": "unit1", "context": "remember this"},
                          approved=True)
        self.assertTrue(cp["ok"], cp)
        path = cp["result"]["path"]
        self.assertTrue(os.path.normcase(os.path.abspath(path)).startswith(
            os.path.normcase(os.path.abspath(self.home))), path)
        restored = hp.call_tool("session_restore", {"label": "unit1"}, approved=True)
        self.assertTrue(restored["ok"], restored)
        self.assertEqual(restored["result"]["checkpoint"]["context"], "remember this")

    def test_delegation_score_log_and_stats(self):
        logged = hp.call_tool("delegation_log", {"model": "unit-model", "score": 0.9,
                                                 "task_type": "code"}, approved=True)
        self.assertTrue(logged["ok"], logged)
        self.assertEqual(logged["result"]["status"], "logged")
        stats = hp.call_tool("delegation_stats", {}, approved=True)
        self.assertTrue(stats["ok"], stats)
        self.assertGreaterEqual(stats["result"]["total_entries"], 1)

    def test_telemetry_stays_in_project_home(self):
        res = hp.call_tool("telemetry_query", {"query_type": "summary", "limit": 5},
                           approved=True)
        self.assertIsInstance(res["ok"], bool)
        self.assertTrue(os.path.isfile(os.path.join(self.home, "telemetry", "events.jsonl")))

    def test_council_uses_ctx_llm_bridge(self):
        calls = []

        def fake_backend(messages=None, **kwargs):
            calls.append(messages)
            return "Fake council answer: proceed carefully."

        hp.configure_llm(fake_backend)
        res = hp.call_tool("council_decide", {"question": "Should we integrate this?"},
                           approved=True)
        self.assertTrue(res["ok"], res)
        self.assertEqual(res["result"]["status"], "success")
        self.assertIn("Fake council answer", res["result"]["synthesized_answer"])
        self.assertGreaterEqual(res["result"]["members_responded"], 3)
        self.assertGreaterEqual(len(calls), 4)  # 3 council roles + judge

    def test_bad_args_rejected_honestly(self):
        res = hp.call_tool("evey_goals", {"action": "list", "bogus": 1}, approved=True)
        self.assertFalse(res["ok"])
        self.assertIn("unsupported arguments", res["error"])

    def test_gateway_call_executes(self):
        res = hp.hermes_run("call", name="evey_goals",
                            payload=json.dumps({"action": "add", "goal": "gateway goal"}),
                            approved=True)
        self.assertTrue(res["ok"], res)
        self.assertEqual(res["result"]["status"], "added")
        blocked = hp.hermes_run("call", name="evey_goals",
                                payload=json.dumps({"action": "list"}), approved=False)
        self.assertFalse(blocked["ok"])


class HermesRegistryTests(unittest.TestCase):
    def test_all_tools_registered_with_gateway(self):
        from brain import tool_registry as tr

        manifest = hp._manifest()
        for name in manifest["tools"]:
            self.assertIn(name, tr.TOOLS, "missing registry tool: %s" % name)
            self.assertIn("approved", tr.TOOLS[name]["params"], name)
        self.assertIn("hermes_plugins", tr.TOOLS)
        self.assertIn("op", tr.TOOLS["hermes_plugins"]["params"])

    def test_run_tool_paths(self):
        from brain import tool_registry as tr

        raw = tr.run_tool("hermes_plugins", op="info")
        if not isinstance(raw, str):
            raw = json.dumps(raw)
        parsed = json.loads(raw)
        self.assertTrue(parsed["ok"])
        self.assertEqual(parsed["tool_count"], 63)

        blocked = tr.run_tool("evey_goals", action="list")
        if not isinstance(blocked, str):
            blocked = json.dumps(blocked)
        parsed_blocked = json.loads(blocked)
        self.assertFalse(parsed_blocked["ok"])
        self.assertIn("approved=true", parsed_blocked["error"])


if __name__ == "__main__":
    unittest.main()
