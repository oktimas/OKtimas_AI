"""Tests for the append-only audit hash chain and safety_vault integration."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from roadmap import audit_chain, audit_viewer


class AuditChainTests(unittest.TestCase):
    def test_append_preserves_plain_history_and_verifies_mixed_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "audit.jsonl"
            plain = {"ts": "old", "act": "legacy", "d": "plain entry"}
            path.write_text(json.dumps(plain) + "\n", encoding="utf-8")

            first = audit_chain.append("new_one", "alpha", path=path, ts="t1")
            second = audit_chain.append("new_two", "beta", path=path, ts="t2")

            rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(rows[0], plain)
            self.assertEqual(rows[1], first)
            self.assertEqual(rows[2], second)
            self.assertEqual(first["prev_hash"], "")
            self.assertEqual(second["prev_hash"], first["hash"])

            report = audit_viewer.verify_chain(rows)
            self.assertTrue(report["ok"])
            self.assertEqual(report["mode"], "mixed")
            self.assertEqual(report["verified"], 2)
            self.assertEqual(report["plain_before"], 1)

    def test_tampering_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "audit.jsonl"
            one = audit_chain.append("a", "one", path=path, ts="t1")
            audit_chain.append("b", "two", path=path, ts="t2")
            rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
            rows[1]["d"] = "tampered"
            self.assertFalse(audit_viewer.verify_chain(rows)["ok"])
            self.assertNotEqual(rows[1]["hash"], one["hash"])

    def test_secret_values_are_masked_before_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "audit.jsonl"
            entry = audit_chain.append("secret_probe", "key sk-abcdefgh12345678",
                                       path=path, ts="t1")
            self.assertNotIn("sk-abcdefgh12345678", entry["d"])
            self.assertIn("MASKED", entry["d"])

    def test_safety_vault_audit_uses_the_chain(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "safety_audit.jsonl"
            from brain import safety_vault
            old = safety_vault.AUDIT_FILE
            try:
                safety_vault.AUDIT_FILE = str(path)
                safety_vault._audit("unit_chain", "detail")
            finally:
                safety_vault.AUDIT_FILE = old
            row = json.loads(path.read_text(encoding="utf-8").strip())
            self.assertIn("hash", row)
            self.assertIn("prev_hash", row)
            self.assertTrue(audit_viewer.verify_chain([row])["ok"])


if __name__ == "__main__":
    unittest.main()
