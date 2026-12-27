"""Programme B14 tests — Batch 14 (600-repo list), native ops."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import programme_b14 as b14  # noqa: E402


class SeedTests(unittest.TestCase):
    def test_list_has_six_hundred_rows_in_order(self):
        rows = b14.specs()
        self.assertEqual(len(rows), 600)
        self.assertEqual([r["num"] for r in rows], list(range(1, 601)))

    def test_every_row_has_domain_and_ops(self):
        for row in b14.specs():
            self.assertIn(row["domain"], b14.OPS_OF_DOMAIN, row["slug"])
            self.assertGreaterEqual(len(row["ops"]), 3)
            self.assertEqual(row["ops"], b14.OPS_OF_DOMAIN[row["domain"]])

    def test_categories_cover_all_ranges(self):
        cats = {r["category"] for r in b14.specs()}
        for _, _, name in b14.CATEGORY_RANGES:
            self.assertIn(name, cats)

    def test_slugs_unique_and_active(self):
        active = b14.active_specs()
        self.assertEqual(len(active), len({r["slug"] for r in active}))
        self.assertFalse(any(r["duplicate_of"] for r in active))


class DuplicateTests(unittest.TestCase):
    def test_preexisting_rows_are_flagged_not_active(self):
        rows = b14.specs()
        dup = [r for r in rows if r["duplicate_of"]]
        self.assertTrue(dup, "batch 14 list repeats earlier integrated repos")
        for row in dup:
            self.assertIn(row["duplicate_of"], ("pre_existing", "same_list"))

    def test_known_overlap_is_flagged(self):
        by = {r["slug"]: r for r in b14.specs()}
        # kimai was already in the master queue before this list
        self.assertEqual(by["kimai/kimai"]["duplicate_of"], "pre_existing")

    def test_tools_only_for_active_rows(self):
        tools = b14.tools()
        per_repo = [k for k in tools if k.startswith("b14_")
                    and k not in ("b14_status", "b14_route")]
        self.assertEqual(len(per_repo), len(b14.active_specs()))


class RunTests(unittest.TestCase):
    def test_demo_works_on_sample(self):
        failures = []
        for spec in b14.active_specs()[::25]:
            out = b14.run_repo(spec["slug"])
            if not out.get("ok"):
                failures.append((spec["slug"], out.get("error")))
        self.assertEqual(failures, [], failures)

    def test_primary_op_accepts_real_input(self):
        spec = next(s for s in b14.active_specs() if s["domain"] == "time")
        out = b14.run_repo(spec["slug"], spec["ops"][0])
        self.assertTrue(out["ok"], out.get("error"))

    def test_every_active_repo_has_a_working_demo(self):
        failures = []
        for spec in b14.active_specs():
            out = b14.run_repo(spec["slug"])
            if not out.get("ok"):
                failures.append((spec["slug"], out.get("error")))
        self.assertEqual(failures, [], "demo failures: %s" % failures[:5])

    def test_unknown_repo_and_op_rejected(self):
        self.assertFalse(b14.run_repo("nope/nope")["ok"])
        spec = b14.active_specs()[0]
        self.assertFalse(b14.run_repo(spec["slug"], "zzz_not_an_op")["ok"])


class InfoRouteStatusTests(unittest.TestCase):
    def test_repo_info(self):
        info = b14.repo_info(b14.active_specs()[0]["slug"])
        self.assertTrue(info["ok"])
        self.assertTrue(info["url"].startswith("https://github.com/"))
        self.assertIn("call", info)

    def test_route_finds_time_repos_for_time_task(self):
        out = b14.b14_route("pomodoro time tracking for focus sessions", 5)
        self.assertTrue(out["ok"])
        self.assertTrue(out["matches"])
        self.assertTrue(all(m["ops"] for m in out["matches"]))

    def test_status_counts(self):
        st = b14.b14_status()
        self.assertEqual(st["total"], 600)
        self.assertGreater(st["active"], 500)
        self.assertEqual(sum(st["categories"].values()), 600)


class RegistryTests(unittest.TestCase):
    def test_tools_registered_in_registry(self):
        from brain.tool_registry import TOOLS
        self.assertIn("b14_status", TOOLS)
        self.assertIn("b14_route", TOOLS)
        key = b14.slug_of(b14.active_specs()[0])
        self.assertIn(key, TOOLS)
        self.assertTrue(TOOLS[key]["func"]()["ok"])
        self.assertEqual(TOOLS["b14_status"]["func"]()["total"], 600)


if __name__ == "__main__":
    unittest.main(verbosity=2)
