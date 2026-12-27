"""Offline tests — education batch 9 (JPlag #595, nbgrader #600)."""
from __future__ import annotations

import json
import unittest

from brain import jplag_integration as jplag
from brain import nbgrader_integration as nb

REPORT = {
    "submission_folder_path": ["a.py", "b.py", "c.py"],
    "similarities": [
        {"first_submission": "a.py", "second_submission": "b.py",
         "similarities": {"JPlag Comparison": 0.82}},
        {"first_submission": "a.py", "second_submission": "c.py",
         "similarities": {"JPlag Comparison": 0.35}},
        {"first_submission": "b.py", "second_submission": "c.py",
         "similarities": {"JPlag Comparison": 91}},
    ],
}

NOTEBOOK = {
    "cells": [
        {"cell_type": "markdown",
         "metadata": {"nbgrader": {"grade_id": "q1", "points": 2, "solution": True}}},
        {"cell_type": "code",
         "metadata": {"nbgrader": {"grade_id": "q2", "points": 3, "solution": True}}},
        {"cell_type": "code", "metadata": {}},
        {"cell_type": "markdown", "metadata": {"nbgrader": {"grade_id": "q3", "points": 1,
                                                           "task": True, "locked": False}}},
    ]
}


class JPlagTests(unittest.TestCase):
    def test_parse(self) -> None:
        out = jplag.parse_report(json.dumps(REPORT))
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["count"], 3)
        self.assertEqual(out["submissions"], 3)
        # percent 91 -> 0.91 should rank first
        self.assertEqual(out["pairs"][0]["first"], "b.py")
        self.assertAlmostEqual(out["pairs"][0]["average_similarity"], 0.91, places=3)

    def test_top_pairs(self) -> None:
        pairs = jplag.parse_report(REPORT)["pairs"]
        out = jplag.top_pairs(pairs, threshold=0.5)
        self.assertEqual(out["count"], 2)
        self.assertAlmostEqual(out["pairs"][0]["average_similarity"], 0.91, places=3)
        self.assertEqual(jplag.top_pairs(pairs, threshold=0.95)["count"], 0)

    def test_bad_input(self) -> None:
        self.assertFalse(jplag.parse_report("not json")["ok"])
        self.assertFalse(jplag.parse_report(42)["ok"])
        self.assertFalse(jplag.top_pairs("nope")["ok"])


class NbgraderTests(unittest.TestCase):
    def test_parse(self) -> None:
        out = nb.parse_notebook(NOTEBOOK)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["cells"], 3)
        self.assertEqual(out["total_points"], 6.0)
        self.assertEqual(out["graded_cells"][0]["grade_id"], "q1")
        self.assertTrue(out["graded_cells"][0]["solution"])
        self.assertTrue(out["graded_cells"][2]["task"])

    def test_validate_ok(self) -> None:
        out = nb.validate(NOTEBOOK)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["problems"], [])

    def test_validate_problems(self) -> None:
        bad = {"cells": [
            {"cell_type": "code", "metadata": {"nbgrader": {"grade_id": "x", "points": 1}}},
            {"cell_type": "code", "metadata": {"nbgrader": {"grade_id": "x", "points": 1}}},
            {"cell_type": "code", "metadata": {"nbgrader": {"grade_id": "y", "points": -1,
                                                           "solution": True, "locked": True}}},
        ]}
        out = nb.validate(bad)
        self.assertFalse(out["ok"])
        self.assertTrue(any("duplicate" in p for p in out["problems"]))
        self.assertTrue(any("negative" in p for p in out["problems"]))
        self.assertTrue(any("both solution and locked" in p for p in out["problems"]))

    def test_bad_input(self) -> None:
        self.assertFalse(nb.parse_notebook("no json")["ok"])
        self.assertFalse(nb.parse_notebook({"cells": "nope"})["ok"])


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertEqual(nb.info()["license"], "BSD-3-Clause")
        self.assertEqual(jplag.info()["license"], "GPL-3.0")


if __name__ == "__main__":
    unittest.main()
