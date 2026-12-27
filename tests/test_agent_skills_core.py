"""Tests for the seven-skill core modules added 2026-12-16.

Covers typed tools (schema/timeout/tier), rate limiting, run budgets and retries,
authorization + API keys, modality detection, the knowledge base (ingest/search/
cite/delete/ACL) and the structured event log (redaction, JSONL, health).

Run: python scripts/run_tests.py tests.test_agent_skills_core
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import authz, knowledge_base, modalities, obslog, rate_limit, run_budget  # noqa: E402
from brain import typed_tools  # noqa: E402


class TypedToolTests(unittest.TestCase):
    def test_valid_call(self):
        out = typed_tools.call("typed_echo", text="hello")
        self.assertTrue(out["ok"])
        self.assertEqual(out["result"], "hello")

    def test_type_and_argument_validation(self):
        bad = typed_tools.call("typed_add", a="3", b=2.0)
        self.assertFalse(bad["ok"])
        self.assertTrue(any("must be float" in e for e in bad["errors"]))
        extra = typed_tools.call("typed_echo", text="x", nope=1)
        self.assertFalse(extra["ok"])
        self.assertTrue(any("unsupported argument" in e for e in extra["errors"]))

    def test_timeout_is_enforced(self):
        out = typed_tools.call("typed_sleep", seconds=2.0)
        self.assertFalse(out["ok"])
        self.assertIn("timeout", out["error"])

    def test_tier_gate_needs_approval(self):
        typed_tools.register(typed_tools.ToolSpec(
            "tier2_demo", lambda value: value * 2,
            [typed_tools.Param("value", int)], tier=2,
            description="test only"), replace=True)
        refused = typed_tools.call("tier2_demo", value=2)
        self.assertFalse(refused["ok"])
        self.assertTrue(refused.get("approval_required"))
        allowed = typed_tools.call("tier2_demo", approved=True, value=2)
        self.assertTrue(allowed["ok"])
        self.assertEqual(allowed["result"], 4)

    def test_tier3_needs_second_approval(self):
        typed_tools.register(typed_tools.ToolSpec(
            "tier3_demo", lambda: "done", [], tier=3), replace=True)
        once = typed_tools.call("tier3_demo", approved=True)
        self.assertFalse(once["ok"])
        self.assertTrue(once.get("second_approval_required"))
        twice = typed_tools.call("tier3_demo", approved=True, second_approval=True)
        self.assertTrue(twice["ok"])


class RateLimitTests(unittest.TestCase):
    def test_burst_then_refuse(self):
        limiter = rate_limit.RateLimiter(capacity=2, refill_per_s=0.0)
        self.assertTrue(limiter.allow("k")["allowed"])
        self.assertTrue(limiter.allow("k")["allowed"])
        denied = limiter.allow("k")
        self.assertFalse(denied["allowed"])
        self.assertGreater(denied["retry_after_s"], 0)

    def test_keys_are_isolated_and_refill(self):
        limiter = rate_limit.RateLimiter(capacity=1, refill_per_s=100.0)
        self.assertTrue(limiter.allow("a")["allowed"])
        self.assertTrue(limiter.allow("b")["allowed"])  # separate bucket
        time.sleep(0.02)
        self.assertTrue(limiter.allow("a")["allowed"])  # refilled


class RunBudgetTests(unittest.TestCase):
    def test_step_budget_is_enforced(self):
        state = run_budget.RunState(run_budget.Budget(max_steps=1))
        state.begin_step("one")
        with self.assertRaises(run_budget.BudgetExceeded):
            state.begin_step("two")

    def test_retry_is_bounded(self):
        calls = {"n": 0}

        def flaky():
            calls["n"] += 1
            if calls["n"] < 3:
                raise RuntimeError("boom")
            return "ok"

        out = run_budget.retry(flaky, attempts=3, base_delay=0)
        self.assertTrue(out["ok"])
        self.assertEqual(out["attempts"], 3)
        failed = run_budget.retry(lambda: 1 / 0, attempts=2, base_delay=0)
        self.assertFalse(failed["ok"])
        self.assertEqual(failed["attempts"], 2)

    def test_plan_order_dependencies_and_failure(self):
        runner = run_budget.PlanRunner(run_budget.RunState())
        runner.add_step("fetch", "web.fetch")
        runner.add_step("summarise", "llm.summarise", depends_on=("fetch",))
        runner.add_step("publish", "publish", depends_on=("summarise",))
        self.assertEqual(runner.order(), ["fetch", "summarise", "publish"])

        def executor(step, state):
            if step.key == "summarise":
                raise ValueError("bad")
            return step.key

        out = runner.run(executor)
        self.assertFalse(out["ok"])
        self.assertEqual(out["failed_step"], "summarise")
        statuses = {s["key"]: s["status"] for s in out["steps"]}
        self.assertEqual(statuses["fetch"], "done")
        self.assertEqual(statuses["summarise"], "failed")
        self.assertEqual(statuses["publish"], "skipped")

    def test_cycle_is_rejected(self):
        runner = run_budget.PlanRunner()
        runner.add_step("a", depends_on=())
        runner.add_step("b", depends_on=("a",))
        runner.steps["a"].depends_on = ("b",)
        with self.assertRaises(ValueError):
            runner.order()


class AuthzTests(unittest.TestCase):
    def test_roles(self):
        viewer = authz.Principal("u1", ("viewer",), "ws1")
        editor = authz.Principal("u2", ("editor",), "ws1")
        self.assertTrue(authz.authorize(viewer, "read", "ws1")["allowed"])
        self.assertFalse(authz.authorize(viewer, "write", "ws1")["allowed"])
        self.assertTrue(authz.authorize(editor, "write", "ws1")["allowed"])
        self.assertFalse(authz.authorize(editor, "read", "ws2")["allowed"])

    def test_admin_required_for_admin_actions(self):
        editor = authz.Principal("u2", ("editor",), "ws1")
        admin = authz.Principal("u3", ("admin",), "ws1")
        self.assertFalse(authz.authorize(editor, "admin.tools", "ws1")["allowed"])
        self.assertTrue(authz.authorize(admin, "admin.tools", "ws1")["allowed"])

    def test_api_key_is_hashed_and_verified(self):
        issued = authz.issue_key("u4", ("editor",), "ws1")
        self.assertTrue(issued["ok"])
        self.assertNotIn(issued["api_key"], json.dumps(authz._KEY_STORE))
        verified = authz.verify_key(issued["api_key"])
        self.assertTrue(verified["ok"])
        self.assertEqual(verified["principal"].user_id, "u4")
        self.assertFalse(authz.verify_key("okt_wrong")["ok"])


class ModalityTests(unittest.TestCase):
    def test_text_always_supported(self):
        self.assertTrue(modalities.supports("text")["available"])
        out = modalities.probe("text", text="hello world")
        self.assertTrue(out["ok"])
        self.assertEqual(out["words"], 2)

    def test_unsupported_reports_reason(self):
        cap = modalities.supports("hologram")
        self.assertFalse(cap["available"])
        self.assertTrue(cap["reason"])

    @unittest.skipUnless(modalities.supports("image")["available"], "Pillow missing")
    def test_image_probe_and_invalid_file(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "x.png"
            Image.new("RGB", (4, 3), "purple").save(path)
            out = modalities.probe("image", path=str(path))
            self.assertTrue(out["ok"], out)
            self.assertEqual(out["size"], [4, 3])
            broken = Path(tmp) / "broken.png"
            broken.write_bytes(b"not an image")
            self.assertFalse(modalities.probe("image", path=str(broken))["ok"])


class KnowledgeBaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_ingest_search_cite_delete(self):
        kb = knowledge_base.KnowledgeBase("t1", root=self.tmp.name)
        out = kb.add_document("doc1",
                              "OKTIMAS stores memory locally. "
                              "Secrets must never be logged in clear text.",
                              source="notes.md", workspace_id="ws1")
        self.assertTrue(out["ok"])
        self.assertGreater(out["chunks_added"], 0)
        hit = kb.search("secrets logged", workspace_id="ws1", k=3)
        self.assertTrue(hit["ok"])
        self.assertIn("retrieved", hit, hit)  # failure message shows the real error
        self.assertGreaterEqual(hit["retrieved"], 1)
        citation = hit["results"][0]["citation"]
        self.assertEqual(citation["source"], "notes.md")
        self.assertIn("offset", citation)
        deleted = kb.delete_source("notes.md", workspace_id="ws1")
        self.assertEqual(deleted["removed"], out["chunks_added"])
        after = kb.search("secrets", workspace_id="ws1")
        self.assertEqual(after["retrieved"], 0)

    def test_workspace_isolation(self):
        kb = knowledge_base.KnowledgeBase("t2", root=self.tmp.name)
        kb.add_document("d1", "alpha bravo charlie", source="a.md",
                        workspace_id="ws1")
        kb.add_document("d2", "alpha bravo charlie", source="b.md",
                        workspace_id="ws2")
        hit = kb.search("alpha", workspace_id="ws1", k=5)
        self.assertTrue(hit["ok"])
        self.assertTrue(all(r["citation"]["source"] == "a.md"
                            for r in hit["results"]))

    def test_empty_kb_says_nothing_searched(self):
        kb = knowledge_base.KnowledgeBase("t3", root=self.tmp.name)
        out = kb.search("anything", workspace_id="ws1")
        self.assertTrue(out["ok"])
        self.assertEqual(out["results"], [])
        self.assertIn("nothing was searched", out["note"])


class ObslogTests(unittest.TestCase):
    def test_redaction(self):
        text = "key sk-abcdefghijklmnop1234 mail a.b@example.com"
        masked = obslog.redact(text)
        self.assertNotIn("sk-abcdefghijklmnop1234", masked)
        self.assertNotIn("a.b@example.com", masked)

    def test_sensitive_fields_are_masked(self):
        rec = obslog._clean({"token": "abc", "password": "p", "note": "ok"})
        self.assertEqual(rec["token"], "***")
        self.assertEqual(rec["password"], "***")

    def test_log_writes_jsonl_and_health(self):
        out = obslog.log_event("test.event", tool="kb", ok=True)
        self.assertTrue(out["ok"])
        events = obslog.tail(5)
        self.assertTrue(events)
        self.assertIn("ts", events[-1])
        self.assertEqual(events[-1]["event"], "test.event")
        self.assertTrue(obslog.health()["writable"])


class RegistryWiringTests(unittest.TestCase):
    """The modules must be reachable by the agent through the real registry."""

    SKILL_TOOLS = ("typed_tools", "run_budget", "kb", "modalities",
                   "rate_limit", "authz", "obslog")

    def test_skill_tools_are_registered(self):
        from brain import tool_registry
        for name in self.SKILL_TOOLS:
            self.assertIn(name, tool_registry.TOOLS, name)
            self.assertTrue(callable(tool_registry.TOOLS[name]["func"]), name)

    def test_registry_enforces_typed_validation(self):
        from brain import tool_registry
        error = tool_registry.validate_tool_arguments("kb", {"action": 5})
        self.assertIn("must be str", error or "")

    def test_registry_calls_work_end_to_end(self):
        from brain import tool_registry
        budget = tool_registry.run_tool("run_budget", action="plan",
                                        steps="fetch;summarise:fetch")
        self.assertTrue(budget["ok"])
        self.assertEqual(budget["order"], ["fetch", "summarise"])
        health = tool_registry.run_tool("obslog", action="health")
        self.assertTrue(health["ok"])
        caps = tool_registry.run_tool("modalities", action="status")
        self.assertIn("text", caps["capabilities"])
        roles = tool_registry.run_tool("authz", action="roles")
        self.assertIn("admin", roles["roles"])
        typed = tool_registry.run_tool("typed_tools", action="call",
                                       tool="typed_add", payload='{"a": 2, "b": 3}')
        self.assertEqual(typed["result"], 5)


if __name__ == "__main__":
    unittest.main()
