"""Tests for Stage 0 platform hardening (locks, claims, disk guard, CI gate).

Run: python scripts/run_tests.py tests.test_platform_hardening
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import disk_guard, platform_locks  # noqa: E402


class FileLockTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.target = Path(self.tmp.name) / "shared.json"

    def test_lock_is_exclusive(self):
        result = {}
        with platform_locks.file_lock(self.target, timeout=1.0) as first:
            self.assertTrue(first)

            def contender():
                with platform_locks.file_lock(self.target, timeout=0.3) as got:
                    result["got"] = got

            thread = threading.Thread(target=contender)
            thread.start()
            thread.join(5)
        self.assertFalse(result.get("got"), "second lock was not blocked")

    def test_lock_released_after_context(self):
        with platform_locks.file_lock(self.target, timeout=1.0) as got:
            self.assertTrue(got)
        with platform_locks.file_lock(self.target, timeout=0.5) as again:
            self.assertTrue(again, "lock was not released")


class ClaimTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self._orig = platform_locks.CLAIMS_FILE
        platform_locks.CLAIMS_FILE = Path(self.tmp.name) / "claims.json"
        self.addCleanup(self._restore)

    def _restore(self):
        platform_locks.CLAIMS_FILE = self._orig

    def test_claim_conflict_and_release(self):
        self.assertTrue(platform_locks.claim("650x", "session-a")["ok"])
        conflict = platform_locks.claim("650x", "session-b")
        self.assertFalse(conflict["ok"])
        self.assertTrue(conflict.get("conflict"))
        self.assertEqual(conflict["owner"], "session-a")
        wrong = platform_locks.release("650x", "session-b")
        self.assertFalse(wrong["ok"])
        self.assertTrue(platform_locks.release("650x", "session-a")["ok"])
        self.assertTrue(platform_locks.claim("650x", "session-b")["ok"])

    def test_same_owner_reclaim_is_fine(self):
        self.assertTrue(platform_locks.claim("650y", "session-a")["ok"])
        self.assertTrue(platform_locks.claim("650y", "session-a")["ok"])
        self.assertEqual(platform_locks.claims()["count"], 1)

    def test_expired_claim_does_not_block(self):
        platform_locks.CLAIMS_FILE.write_text(json.dumps({
            "650z": {"owner": "old", "expires_at": "2000-01-01T00:00:00+00:00"},
        }), encoding="utf-8")
        out = platform_locks.claim("650z", "new")
        self.assertTrue(out["ok"])
        self.assertEqual(out["owner"], "new")

    def test_check_reports_owner(self):
        platform_locks.claim("650q", "session-c")
        out = platform_locks.tool_platform_claim(action="check", list_id="650q")
        self.assertTrue(out["claimed"])
        self.assertEqual(out["entry"]["owner"], "session-c")


class DiskGuardTests(unittest.TestCase):
    def test_ensure_space_math(self):
        self.assertTrue(disk_guard.ensure_space(0, "C:/")["ok"])
        huge = disk_guard.ensure_space(10_000, "C:/")
        self.assertFalse(huge["ok"])
        self.assertIn("below", huge["reason"])

    def test_work_drive_is_stable(self):
        out = disk_guard.choose_work_drive(min_gb=0)
        self.assertTrue(out["ok"])
        self.assertIn(out["drive"], disk_guard.STABLE_DRIVES)
        self.assertNotIn(out["drive"], disk_guard.EPHEMERAL_DRIVES)

    def test_status_marks_ephemeral(self):
        status = disk_guard.status(0)
        self.assertTrue(status["ok"])
        kinds = {row["drive"]: row["kind"] for row in status["drives"]}
        self.assertEqual(kinds.get("D:"), "stable")
        self.assertEqual(kinds.get("X:"), "ephemeral")


class CiGateTests(unittest.TestCase):
    def test_dry_run_plan(self):
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from scripts import ci_gate
        with tempfile.TemporaryDirectory() as tmp:
            code = ci_gate.main(["--dry-run", "--json", str(Path(tmp) / "ci.json")])
        self.assertEqual(code, 0)
        steps = ci_gate._plan(False)
        names = [Path(cmd[1]).name for cmd in steps]
        self.assertEqual(names, ["tool_health_ci.py", "run_tests.py", "verify.py"])
        self.assertNotIn("verify.py", [Path(c[1]).name for c in ci_gate._plan(True)])

    def test_registry_tools_registered(self):
        from brain import tool_registry
        for name in ("platform_claim", "disk_guard"):
            self.assertIn(name, tool_registry.TOOLS)
        out = tool_registry.run_tool("disk_guard", action="drive", min_gb=0)
        self.assertTrue(out["ok"])


class ClaimCliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self._orig = platform_locks.CLAIMS_FILE
        platform_locks.CLAIMS_FILE = Path(self.tmp.name) / "claims.json"
        self.addCleanup(self._restore)

    def _restore(self):
        platform_locks.CLAIMS_FILE = self._orig

    def test_cli_claim_conflict_and_release(self):
        from scripts import claim_batch
        self.assertEqual(claim_batch.main(["claim", "650cli", "--owner", "a"]), 0)
        self.assertEqual(claim_batch.main(["claim", "650cli", "--owner", "b"]), 1)
        self.assertEqual(claim_batch.main(["release", "650cli", "--owner", "a"]), 0)
        self.assertEqual(claim_batch.main(["claim", "650cli", "--owner", "b"]), 0)


if __name__ == "__main__":
    unittest.main()
