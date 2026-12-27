"""Programme B2 tests — 216 business/memory/context repos, native ops."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import programme_b2 as b2  # noqa: E402


class SeedTests(unittest.TestCase):
    def test_seed_has_two_hundred_sixteen_rows(self):
        rows = b2.specs("B2")
        self.assertEqual(len(rows), 216)
        nums = [r["num"] for r in rows]
        self.assertEqual(nums, list(range(1, 217)))

    def test_slugs_well_formed_and_repeats_flagged(self):
        rows = b2.specs("B2")
        for row in rows:
            self.assertIn("/", row["slug"])
        repeats = [r for r in rows if r.get("duplicate_of") == "same_list"]
        self.assertTrue(repeats, "the user's list repeats at least one repo")
        # every slug appears once as active
        active = [r["slug"] for r in b2.active_specs("B2")]
        self.assertEqual(len(active), len(set(active)))

    def test_every_row_has_a_domain_and_ops(self):
        for row in b2.specs("B2"):
            self.assertIn(row["domain"], b2.OPS_OF_DOMAIN)
            self.assertGreaterEqual(len(row["ops"]), 3)
            self.assertEqual(row["ops"], b2.OPS_OF_DOMAIN[row["domain"]])

    def test_categories_all_mapped(self):
        for row in b2.specs("B2"):
            self.assertIn(row["category"].casefold(), b2.DOMAIN_OF,
                          "unmapped category: %s" % row["category"])


class DuplicateTests(unittest.TestCase):
    def test_existing_work_is_marked_not_duplicated(self):
        dup = [r for r in b2.specs("B2") if r.get("duplicate_of")]
        self.assertGreaterEqual(len(dup), 10)
        for row in dup:
            self.assertIn(row["duplicate_of"],
                          ("empire_550", "existing_integration", "same_list"))

    def test_active_set_excludes_duplicates(self):
        active = b2.active_specs("B2")
        self.assertEqual(len(active) + len([r for r in b2.specs("B2") if r["duplicate_of"]]),
                         len(b2.specs("B2")))
        self.assertFalse(any(r["duplicate_of"] for r in active))

    def test_known_duplicates_are_flagged(self):
        rows = b2.specs("B2")
        by = {r["slug"]: r for r in rows}
        self.assertEqual(by["getzep/graphiti"]["duplicate_of"], "empire_550")
        mem0 = [r for r in rows if r["slug"] == "mem0ai/mem0"]
        self.assertEqual(len(mem0), 2)                       # the user listed it twice
        self.assertIn("existing_integration", {r["duplicate_of"] for r in mem0})
        self.assertIn("same_list", {r["duplicate_of"] for r in mem0})


class RunTests(unittest.TestCase):
    def test_demo_call_works_for_every_active_repo(self):
        failures = []
        for spec in b2.active_specs("B2"):
            out = b2.run_repo(spec["slug"])
            if not out.get("ok"):
                failures.append((spec["slug"], out.get("error")))
        self.assertEqual(failures, [], "demo failures: %s" % failures[:5])

    def test_primary_op_accepts_a_real_input(self):
        spec = next(s for s in b2.active_specs("B2") if s["domain"] == "memory")
        out = b2.run_repo(spec["slug"], "rank",
                          candidates=["retrieval then compare", "answer directly"],
                          goal="retrieval and comparison", k=2)
        self.assertTrue(out["ok"], out.get("error"))

    def test_unknown_repo_and_op_are_rejected(self):
        self.assertFalse(b2.run_repo("nope/nope")["ok"])
        spec = b2.active_specs("B2")[0]
        self.assertFalse(b2.run_repo(spec["slug"], "quant_plan")["ok"])


class InfoAndRouteTests(unittest.TestCase):
    def test_repo_info_payload(self):
        info = b2.repo_info(b2.active_specs("B2")[0]["slug"])
        self.assertTrue(info["ok"])
        self.assertTrue(info["url"].startswith("https://github.com/"))
        self.assertIn("call", info)

    def test_route_prefers_memory_for_memory_tasks(self):
        out = b2.b2_route("design long-term memory with decay and profiles", 5)
        self.assertTrue(out["ok"])
        self.assertTrue(out["routes"])
        self.assertTrue(all(r["op"] for r in out["routes"]))

    def test_status_counts(self):
        st = b2.b2_status()
        self.assertEqual(st["total"], 216)
        self.assertGreater(st["active"], 180)
        self.assertEqual(sum(st["categories"].values()), 216)


class RegistryTests(unittest.TestCase):
    def test_tools_registered(self):
        from brain.tool_registry import TOOLS
        self.assertIn("b2_status", TOOLS)
        self.assertIn("b2_route", TOOLS)
        active = b2.active_specs("B2")
        key = b2.slug_of(active[0])
        self.assertIn(key, TOOLS)
        self.assertTrue(TOOLS[key]["func"]()["ok"])
        self.assertEqual(TOOLS["b2_status"]["func"]()["total"], 216)


class HintTests(unittest.TestCase):
    """The agent loop must see B2 tools for business/memory/context requests."""

    def test_memory_request_gets_a_hint(self):
        hint = b2.b2_hint("design long-term memory with decay and user profiles")
        self.assertIn("[PROGRAMME B2", hint)
        self.assertIn("tool `b2_", hint)

    def test_marketing_request_gets_a_funnel_op(self):
        hint = b2.b2_hint("launch a marketing campaign funnel")
        self.assertIn("funnel_analysis", hint)

    def test_chat_stays_quiet(self):
        for text in ("kya haal hai bhai", "thanks", "hi"):
            self.assertEqual(b2.b2_hint(text), "", text)

    def test_prompt_contains_b2_block_for_real_task(self):
        import brain.master_brain as mb
        from unittest import mock
        captured = {}

        def fake_ask(prompt):
            captured["prompt"] = prompt
            return {"understood": "t", "is_question": False, "steps": [], "answer": "ok"}

        with mock.patch.object(mb, "universal_llm", mock.Mock(ask=fake_ask)):
            mb.MasterBrain().think("design long-term memory with decay and user profiles")
        prompt = captured.get("prompt", "")
        self.assertIn("[PROGRAMME B2", prompt)
        self.assertIn("14. [PROGRAMME B2]", prompt)


class CanonicalLinkTests(unittest.TestCase):
    """Dead-link rows may carry a verified canonical identity."""

    def test_canonical_rows_are_flagged_live(self):
        rows = [r for r in b2.specs("B2") if r.get("canonical_slug")]
        self.assertGreaterEqual(len(rows), 70)
        verified = [r for r in rows if r.get("link_status") == "live_canonical"]
        self.assertGreaterEqual(len(verified), 70)
        for row in verified:
            self.assertTrue(row["canonical_slug"].count("/") == 1)
            self.assertIn(row.get("canonical_link"), ("live", None))

    def test_status_counts_canonical(self):
        st = b2.b2_status()
        self.assertGreaterEqual(st.get("canonical_resolved", 0), 60)


if __name__ == "__main__":
    unittest.main(verbosity=2)
