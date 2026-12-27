"""Router quality guardrails.

Numbers come from scripts/empire_router_bench.py:
  * core set: written while building the router (tuned) — must stay perfect
  * held-out / fresh sets: used during alias work — must stay high
  * FINAL set: written once and never tuned — the honest generalisation number

The FINAL threshold is deliberately low: it is a regression floor, not a target.
Raising it without improving the router on unseen phrasing would be dishonest.
"""
from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import empire_router_bench as bench  # noqa: E402


class RouterBenchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = bench.bench()

    def test_core_cases_stay_perfect(self):
        self.assertGreaterEqual(self.data["joint_precision_at_1"], 0.9)

    def test_held_out_sets(self):
        self.assertGreaterEqual(self.data["holdout_joint_precision_at_1"], 0.6)
        self.assertGreaterEqual(self.data["fresh_joint_precision_at_1"], 0.5)

    def test_final_holdout_regression_floor(self):
        self.assertGreaterEqual(self.data["final_joint_precision_at_1"], 0.3,
                                "free-form routing regressed: %s" % self.data["final_failures"][:5])

    def test_every_case_returns_a_callable_route(self):
        from brain.tool_registry import TOOLS
        for row in self.data["rows"]:
            self.assertTrue(row["got_slug"], row["task"])
            self.assertTrue(row["got_op"], row["task"])
        self.assertIn("empire_route", TOOLS)


if __name__ == "__main__":
    unittest.main(verbosity=2)
