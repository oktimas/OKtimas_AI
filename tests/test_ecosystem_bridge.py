"""Tests — ecosystem bridge (real, gated access to installed repos)."""
from __future__ import annotations

import unittest

from brain import ecosystem_bridge as eb


class ManifestTests(unittest.TestCase):
    def test_repo_lookup(self) -> None:
        row = eb.repo(378)
        self.assertTrue(row["ok"])
        self.assertEqual(row["slug"], "tobymao/sqlglot")
        self.assertIn("sqlglot", row["package_guess"])

    def test_unknown_repo(self) -> None:
        self.assertFalse(eb.repo(9999)["ok"])
        self.assertFalse(eb.repo("abc")["ok"])


class GateTests(unittest.TestCase):
    def test_license_gated_repo_refused(self) -> None:
        for num in (28, 49):
            gate = eb.gate_for(num)
            self.assertIsNotNone(gate, f"repo {num} should be gated")
            out = eb.discover(num)
            self.assertFalse(out["ok"])
            self.assertIn("gated", out["error"])
            called = eb.call(num, "parse", [], approved=True)
            self.assertFalse(called["ok"])

    def test_install_gated_repo_refused(self) -> None:
        out = eb.discover(50)
        self.assertFalse(out["ok"])
        self.assertIn("gated", out["error"])


class StatusTests(unittest.TestCase):
    def test_status_counts(self) -> None:
        out = eb.status()  # lazy: no package imports
        self.assertTrue(out["ok"])
        self.assertGreaterEqual(out["installed_count"], 20)
        self.assertIsNone(out["importable_count"])
        self.assertGreaterEqual(out["gated_count"], 3)


class DiscoverTests(unittest.TestCase):
    def test_discover_sqlglot(self) -> None:
        out = eb.discover(378)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["module"], "sqlglot")
        names = {op["name"] for op in out["ops"]}
        self.assertIn("parse_one", names)

    def test_discover_has_only_safe_verbs(self) -> None:
        out = eb.discover(1157)  # pyparsing
        self.assertTrue(out["ok"], out)
        for op in out["ops"]:
            lowered = op["name"].lower()
            self.assertTrue(any(lowered.startswith(v) for v in eb.SAFE_VERBS),
                            op["name"])


class CallTests(unittest.TestCase):
    def test_call_requires_approval(self) -> None:
        out = eb.call(378, "parse_one", ["SELECT 1"])
        self.assertFalse(out["ok"])
        self.assertIn("approval required", out["error"])

    def test_real_call_sqlglot(self) -> None:
        out = eb.call(378, "parse_one", ["SELECT 1"], approved=True)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["op"], "parse_one")
        self.assertIn("result", out)

    def test_real_call_pyparsing(self) -> None:
        # pyparsing has Word(); "word" is not a safe verb, so use a safe one
        # (there may be none) — we assert the refusal path instead.
        out = eb.call(1157, "Word", ["abc"], approved=True)
        self.assertFalse(out["ok"])
        self.assertIn("not allowed", out["error"])

    def test_unknown_op_refused(self) -> None:
        out = eb.call(378, "drop_all_tables", [], approved=True)
        self.assertFalse(out["ok"])
        self.assertIn("not allowed", out["error"])

    def test_missing_function(self) -> None:
        out = eb.call(378, "get_a_function_that_does_not_exist", [], approved=True)
        self.assertFalse(out["ok"])
        self.assertIn("not callable", out["error"])

    def test_bad_argument_types(self) -> None:
        out = eb.call(378, "parse_one", [object()], approved=True)
        self.assertFalse(out["ok"])
        self.assertIn("unsupported argument", out["error"])

    def test_unknown_repo_call(self) -> None:
        out = eb.call(9999, "parse", [], approved=True)
        self.assertFalse(out["ok"])

    def test_info(self) -> None:
        info = eb.info()
        self.assertTrue(info["approval_required"])
        self.assertIn("eco_call", info["native_tools"])


if __name__ == "__main__":
    unittest.main()
