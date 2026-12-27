"""Tests — repo verifier tools (truth + approval gates)."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from brain import repo_verifier as rv


class TruthTests(unittest.TestCase):
    def test_status_has_counts(self) -> None:
        out = rv.status()
        if not out.get("ok"):
            self.skipTest("verification file not generated yet")
        for key in ("total", "cloned", "integrated", "missing"):
            self.assertIn(key, out)
        self.assertGreater(out["total"], 1000)
        self.assertGreaterEqual(out["cloned"], 0)

    def test_missing_returns_rows(self) -> None:
        out = rv.missing(limit=5)
        if not out.get("ok"):
            self.skipTest("verification file not generated yet")
        self.assertLessEqual(out["returned"], 5)
        for row in out["repos"]:
            self.assertIn("slug", row)
            self.assertFalse(row["cloned"])

    def test_check_by_slug(self) -> None:
        data = json.loads(rv.VERIFY.read_text(encoding="utf-8")) if rv.VERIFY.is_file() else None
        if not data or not data.get("repos"):
            self.skipTest("verification file not generated yet")
        sample = data["repos"][0]["slug"]
        out = rv.check(sample)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["slug"], sample)

    def test_check_unknown(self) -> None:
        self.assertFalse(rv.check("definitely/not-a-real-repo-xyz")["ok"])
        self.assertFalse(rv.check("")["ok"])


class GateTests(unittest.TestCase):
    def test_refresh_requires_approval(self) -> None:
        self.assertFalse(rv.refresh()["ok"])
        self.assertIn("approved=True", rv.refresh()["error"])

    def test_clone_requires_approval(self) -> None:
        self.assertFalse(rv.clone_missing(limit=1)["ok"])
        self.assertIn("approved=True", rv.clone_missing(limit=1)["error"])

    def test_info(self) -> None:
        info = rv.info()
        self.assertIn("repos_status", info["native_tools"])
        self.assertIn("repos_clone_missing", info["approval_required_for"])


if __name__ == "__main__":
    unittest.main()
