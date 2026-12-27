"""The consolidated invariant audit must stay green (CI guard).

`scripts/empire_invariants.py` runs every value-level invariant from every table.
This test pins that behaviour so a wrong invariant cannot land silently.
"""
from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import empire_invariants as inv  # noqa: E402
from brain import empire_repos as er  # noqa: E402


class InvariantAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = inv.audit()

    def test_no_invariant_fails(self):
        self.assertEqual(self.data["failures"], [],
                         "failing invariants: %s" % self.data["failures"][:6])

    def test_every_op_has_a_value_level_invariant(self):
        self.assertEqual(self.data["ops_without_invariant"], [],
                         "ops without invariant: %s" % self.data["ops_without_invariant"][:10])

    def test_tables_are_loaded_and_counted(self):
        self.assertGreaterEqual(len(self.data["tables"]), 1)
        self.assertGreaterEqual(self.data["invariants_run"], self.data["ops"] * 0.9)

    def test_overlap_is_reported_not_hidden(self):
        self.assertGreaterEqual(self.data["overlap_ops"], 0)
        self.assertLessEqual(len(self.data["overlap_sample"]), 20)

    def test_coverage_matches_programme(self):
        self.assertEqual(self.data["ops"], len(er.OP_IMPL))
        self.assertEqual(self.data["ops_with_invariant"], len(er.OP_IMPL))


if __name__ == "__main__":
    unittest.main(verbosity=2)
