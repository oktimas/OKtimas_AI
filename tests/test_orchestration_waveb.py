# -*- coding: utf-8 -*-
"""Wave B tests — Orchestration (tool router + planner v4 + registry bridge).

Real registry par router tests + fake tools par execution/approval tests.
Network par kuch nahi jata.
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.orchestration_v4 import planner_v4 as p4  # noqa: E402
from brain.orchestration_v4 import tool_router as tr  # noqa: E402


class RouterRealTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.router = tr.get_router()
        cls.router.ensure()

    def _names(self, query, k=5):
        return [c["tool"] for c in self.router.search(query, k=k)]

    def test_router_has_full_registry_index(self):
        self.assertGreaterEqual(self.router.tool_count, 20000)

    def test_roman_urdu_weather(self):
        self.assertEqual(self._names("Karachi ka mausam batao", 3)[0], "weather")

    def test_screenshot(self):
        self.assertIn(self._names("screenshot lo", 3)[0], ("screenshot", "okt_screenshot"))

    def test_translate(self):
        self.assertEqual(self._names("ye text urdu me translate karo", 3)[0], "translate")

    def test_github_search(self):
        self.assertEqual(self._names("github par repositories search karo", 3)[0], "github_search")

    def test_galaxy_routing(self):
        names = self._names("Hyprland window manager ke baare me batao", 5)
        self.assertEqual(names[0], "galaxy_001_hyprland")

    def test_unknown_empty_query_returns_nothing(self):
        self.assertEqual(self.router.search("", 5), [])
        self.assertEqual(self.router.search("   ???  ", 5), [])

    def test_scores_sorted_descending(self):
        res = self.router.search("docker containers list karo", k=5)
        scores = [c["score"] for c in res]
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertLessEqual(len(res), 5)

    def test_temperature_routes_to_weather(self):
        self.assertEqual(self._names("Islamabad ka temperature check karo", 3)[0], "weather")

    def test_camelcase_galaxy_tool_found(self):
        names = self._names("magic wormhole info", 5)
        self.assertIn("galaxy_096_magicwormhole", names)

    def test_date_tool_from_urdu_tareekh(self):
        self.assertEqual(self._names("aaj ki tareekh batao", 3)[0], "date")

    def test_risk_classification(self):
        self.assertEqual(tr.classify_risk("galaxy_001_hyprland", {}), "read")
        self.assertEqual(tr.classify_risk("email_send", {}), "write")
        self.assertEqual(tr.classify_risk("delete_file", {}), "write")
        self.assertEqual(tr.classify_risk("format_disk", {}), "critical")
        self.assertEqual(tr.classify_risk("file_read", {"permission": "read-only"}), "read")


class PlannerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.router = tr.get_router()
        cls.router.ensure()

    def test_split_multigoal_urdu(self):
        parts = p4.split_goal("Karachi ka mausam batao aur translate karo")
        self.assertEqual(len(parts), 2)

    def test_split_does_not_break_and_phrase(self):
        parts = p4.split_goal("send email to boss with subject and body")
        self.assertEqual(len(parts), 1, parts)

    def test_split_respects_max_steps(self):
        goal = " and ".join(f"task number {i} karo" for i in range(8))
        self.assertLessEqual(len(p4.split_goal(goal, max_steps=3)), 3)

    def test_plan_is_valid_and_routed(self):
        plan = p4.plan_goal("Karachi ka mausam batao aur translate karo", router=self.router)
        self.assertEqual(plan["status"], "ready")
        self.assertEqual(p4.validate_plan(plan), [])
        self.assertEqual(plan["steps"][0]["tool"], "weather")
        self.assertEqual(plan["steps"][1]["tool"], "translate")
        self.assertLessEqual(len(plan["steps"][0]["candidates"]), 5)

    def test_plan_needs_approval_for_write(self):
        plan = p4.plan_goal("screenshot lo", router=self.router)
        self.assertTrue(plan["needs_approval"])
        self.assertTrue(plan["steps"][0]["needs_approval"])
        self.assertEqual(plan["steps"][0]["risk"], "write")

    def test_plan_read_does_not_need_approval(self):
        plan = p4.plan_goal("Karachi ka mausam batao", router=self.router)
        self.assertFalse(plan["needs_approval"])

    def test_validate_plan_catches_bad_plan(self):
        self.assertTrue(p4.validate_plan({"goal": "", "steps": []}))
        bad = {"goal": "x", "budget": {"max_steps": 1, "top_k": 2},
               "steps": [{"step": 2, "goal": "g", "tool": "t", "risk": "bogus",
                          "needs_approval": False, "candidates": [], "verify": {}}]}
        issues = p4.validate_plan(bad)
        self.assertGreaterEqual(len(issues), 2)

    def test_dry_run_never_executes(self):
        plan = p4.plan_goal("screenshot lo", router=self.router)
        res = p4.execute_plan(plan, dry_run=True, tools={})
        self.assertEqual(res["status"], "dry_run")
        self.assertEqual(res["executed"], 0)
        self.assertTrue(res["needs_approval"])


class PlannerExecutionFakeTests(unittest.TestCase):
    """Fake tools par execution engine — approval, retry, budget, error."""

    def _plan(self):
        return {
            "plan_id": "test-1", "goal": "test",
            "budget": {"max_steps": 3, "top_k": 5, "tokens_est": 540, "seconds_est": 30},
            "status": "ready",
            "steps": [
                {"step": 1, "goal": "read", "tool": "fake_read", "params": {"q": "hi"},
                 "risk": "read", "needs_approval": False, "candidates": [{"tool": "fake_read"}],
                 "verify": {"type": "non_error"}},
                {"step": 2, "goal": "write", "tool": "fake_write", "params": {},
                 "risk": "write", "needs_approval": True, "candidates": [{"tool": "fake_write"}],
                 "verify": {"type": "non_error"}},
            ],
        }

    def test_read_runs_write_needs_approval(self):
        calls = []

        def fake_read(q=""):
            calls.append(("read", q))
            return {"ok": True, "echo": q}

        def fake_write():
            calls.append(("write", None))
            return {"ok": True}

        tools = {"fake_read": {"func": fake_read, "params": ["q"]},
                 "fake_write": {"func": fake_write, "params": []}}
        res = p4.execute_plan(self._plan(), tools=tools, dry_run=False, approve=False)
        self.assertEqual(res["completed"], 1)
        self.assertEqual(res["needs_approval"], 1)
        self.assertEqual(calls, [("read", "hi")])

    def test_approve_runs_write(self):
        tools = {"fake_read": {"func": lambda q="": {"ok": True}, "params": ["q"]},
                 "fake_write": {"func": lambda: {"ok": True}, "params": []}}
        res = p4.execute_plan(self._plan(), tools=tools, dry_run=False, approve=True)
        self.assertEqual(res["completed"], 2)
        self.assertEqual(res["failed"], 0)

    def test_tool_exception_is_retried_then_failed(self):
        attempts = {"n": 0}

        def flaky(q=""):
            attempts["n"] += 1
            raise RuntimeError("boom")

        tools = {"fake_read": {"func": flaky, "params": ["q"]},
                 "fake_write": {"func": lambda: {"ok": True}, "params": []}}
        plan = self._plan()
        plan["steps"] = plan["steps"][:1]
        res = p4.execute_plan(plan, tools=tools, dry_run=False, retries=1)
        self.assertEqual(res["failed"], 1)
        self.assertEqual(attempts["n"], 2)

    def test_tool_dict_error_not_retried(self):
        attempts = {"n": 0}

        def err(q=""):
            attempts["n"] += 1
            return {"error": "nope"}

        tools = {"fake_read": {"func": err, "params": ["q"]}}
        plan = self._plan()
        plan["steps"] = plan["steps"][:1]
        res = p4.execute_plan(plan, tools=tools, dry_run=False, retries=2)
        self.assertEqual(res["failed"], 1)
        self.assertEqual(attempts["n"], 1)

    def test_budget_deadline_skips_remaining(self):
        import time

        def slow(q=""):
            time.sleep(0.15)
            return {"ok": True}

        tools = {"fake_read": {"func": slow, "params": ["q"]}}
        plan = self._plan()
        plan["steps"] = [dict(plan["steps"][0]), dict(plan["steps"][0], step=2),
                         dict(plan["steps"][0], step=3)]
        res = p4.execute_plan(plan, tools=tools, dry_run=False, max_seconds=0.1)
        statuses = [s["status"] for s in res["steps"]]
        self.assertIn("skipped_budget", statuses)

    def test_missing_tool_is_failed_not_crash(self):
        res = p4.execute_plan(self._plan(), tools={}, dry_run=False)
        self.assertGreaterEqual(res["failed"], 1)


class RegistryBridgeTests(unittest.TestCase):
    def test_tools_registered_and_callable(self):
        from brain.tool_registry import TOOLS
        for name in ("okt_route_tool", "okt_plan_v4", "okt_router_stats"):
            self.assertIn(name, TOOLS, name)
            spec = TOOLS[name]
            self.assertTrue(callable(spec["func"]), name)
            self.assertEqual(set(spec["params"]) - {"query", "k", "goal", "max_steps",
                                                    "approve", "text"}, set(), name)

    def test_route_tool_via_registry(self):
        from brain.tool_registry import TOOLS
        res = TOOLS["okt_route_tool"]["func"](query="Karachi ka mausam batao", k=3)
        self.assertEqual(res["candidates"][0]["tool"], "weather")

    def test_plan_v4_via_registry_dry_run(self):
        from brain.tool_registry import TOOLS
        res = TOOLS["okt_plan_v4"]["func"](goal="screenshot lo", max_steps=3)
        self.assertEqual(res["preview"]["status"], "dry_run")
        self.assertEqual(res["preview"]["executed"], 0)
        self.assertTrue(res["plan"]["needs_approval"])


class RouterCacheTests(unittest.TestCase):
    """Persistent index cache — hit/miss/corrupt/disabled sab honest branches."""

    def _tools(self):
        return {
            "weather": {"desc": "Weather forecast and temperature for a city",
                        "params": ["city"]},
            "translate": {"desc": "Translate text between languages",
                          "params": ["text", "target"]},
            "file_create": {"desc": "Create a file on disk", "params": ["path"],
                            "permission": "write"},
        }

    def test_cache_written_then_loaded_with_same_results(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            cache = os.path.join(td, "idx.pkl")
            r1 = tr.ToolRouter(tools=self._tools(), cache_path=cache)
            r1.ensure()
            self.assertEqual(r1.stats()["cache"], "built")
            self.assertTrue(os.path.exists(cache))

            r2 = tr.ToolRouter(tools=self._tools(), cache_path=cache)
            r2.ensure()
            self.assertEqual(r2.stats()["cache"], "hit")
            for query in ("mausam batao", "translate text", "file banao"):
                self.assertEqual(
                    [c["tool"] for c in r1.search(query, 3)],
                    [c["tool"] for c in r2.search(query, 3)], query)
            self.assertEqual(r1.stats()["index_terms"], r2.stats()["index_terms"])
            self.assertEqual(r2.get_tool("weather")["params"], ["city"])

    def test_fingerprint_change_rebuilds(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            cache = os.path.join(td, "idx.pkl")
            r1 = tr.ToolRouter(tools=self._tools(), cache_path=cache)
            r1.ensure()
            changed = self._tools()
            changed["zebra_tool"] = {"desc": "Zebra stripe pattern generator",
                                     "params": []}
            r2 = tr.ToolRouter(tools=changed, cache_path=cache)
            r2.ensure()
            self.assertEqual(r2.stats()["cache"], "built")
            self.assertEqual(r2.stats()["tools"], 4)
            self.assertEqual(r2.search("zebra stripes", 3)[0]["tool"], "zebra_tool")

    def test_corrupt_cache_rebuilds_not_crash(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            cache = os.path.join(td, "idx.pkl")
            with open(cache, "wb") as fh:
                fh.write(b"not a pickle at all")
            r = tr.ToolRouter(tools=self._tools(), cache_path=cache)
            r.ensure()
            self.assertEqual(r.stats()["cache"], "built")
            self.assertEqual(r.search("weather", 3)[0]["tool"], "weather")

    def test_wrong_cache_version_rebuilds(self):
        import pickle
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            cache = os.path.join(td, "idx.pkl")
            r1 = tr.ToolRouter(tools=self._tools(), cache_path=cache)
            r1.ensure()
            with open(cache, "rb") as fh:
                data = pickle.loads(fh.read())
            data["v"] = tr._CACHE_VERSION + 99
            with open(cache, "wb") as fh:
                fh.write(pickle.dumps(data))
            r2 = tr.ToolRouter(tools=self._tools(), cache_path=cache)
            r2.ensure()
            self.assertEqual(r2.stats()["cache"], "built")

    def test_cache_disabled_writes_nothing(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            cache = os.path.join(td, "idx.pkl")
            r = tr.ToolRouter(tools=self._tools(), cache_path=cache, use_cache=False)
            r.ensure()
            self.assertEqual(r.stats()["cache"], "disabled")
            self.assertFalse(os.path.exists(cache))
            self.assertEqual(r.search("weather", 3)[0]["tool"], "weather")

    def test_env_switch_disables_cache(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            cache = os.path.join(td, "idx.pkl")
            old = os.environ.get("OKTIMAS_ROUTER_CACHE")
            os.environ["OKTIMAS_ROUTER_CACHE"] = "0"
            try:
                r = tr.ToolRouter(tools=self._tools(), cache_path=cache)
                r.ensure()
                self.assertEqual(r.stats()["cache"], "disabled")
                self.assertFalse(os.path.exists(cache))
            finally:
                if old is None:
                    os.environ.pop("OKTIMAS_ROUTER_CACHE", None)
                else:
                    os.environ["OKTIMAS_ROUTER_CACHE"] = old


if __name__ == "__main__":
    unittest.main(verbosity=2)
