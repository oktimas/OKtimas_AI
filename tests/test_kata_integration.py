# -*- coding: utf-8 -*-
"""Tests for the native Kata integration (kenn-io/kata, MIT).

Runs the real kata v0.28.0 binary in an isolated project-local ledger
(``data/_kata_test_*``) and verifies the full issue lifecycle end to end.
"""
import json
import os
import shutil
import sys
import unittest
import uuid
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import kata_integration as kata


class KataIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.base = os.path.join(ROOT, "data", "_kata_test_" + uuid.uuid4().hex[:8])
        self.ws = os.path.join(self.base, "ws")
        os.makedirs(self.ws, exist_ok=True)
        self.env = mock.patch.dict(os.environ, {
            "OKTIMAS_KATA_HOME": os.path.join(self.base, "home"),
            "OKTIMAS_KATA_RUNTIME": os.path.join(self.base, "home", "run"),
            "OKTIMAS_KATA_WORKSPACE": self.ws,
        })
        self.env.start()
        self.addCleanup(self._cleanup)

    def _cleanup(self):
        try:
            kata._run(["daemon", "stop"], project=False, timeout=20)
        except Exception:
            pass
        self.env.stop()
        shutil.rmtree(self.base, ignore_errors=True)

    def test_info_reports_upstream_and_ops(self):
        info = kata.kata_run("info")
        self.assertEqual(info["upstream"], "https://github.com/kenn-io/kata")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("create", info["ops"])
        self.assertIn("close", info["write_ops"])

    @unittest.skipUnless(kata.is_available(), "kata binary not vendored")
    def test_version_real_binary(self):
        res = kata.kata_run("version")
        self.assertTrue(res["ok"], res.get("error"))
        self.assertEqual(res["version"]["name"], "kata")
        self.assertTrue(res["version"]["version"].startswith("v0."))

    def test_write_gate_blocks_without_approval(self):
        for op, kw in (("init", {}), ("create", {"title": "x"}),
                       ("claim", {"ref": "abcd"}),
                       ("comment", {"ref": "abcd", "body": "x"}),
                       ("close", {"ref": "abcd", "message": "done"})):
            res = kata.kata_run(op, approved=False, **kw)
            self.assertFalse(res["ok"], op)
            self.assertIn("approved=true", res["error"], op)

    @unittest.skipUnless(kata.is_available(), "kata binary not vendored")
    def test_full_issue_lifecycle(self):
        init = kata.kata_run("init", approved=True)
        self.assertTrue(init["ok"], init.get("error"))

        created = kata.kata_run("create", title="kata integration smoke",
                                body="created by OKTIMAS test", approved=True)
        self.assertTrue(created["ok"], created.get("error"))
        ref = created["issue"]["short_id"]
        self.assertTrue(ref)

        listed = kata.kata_run("list")
        self.assertTrue(listed["ok"], listed.get("error"))
        self.assertEqual(listed["count"], 1)
        self.assertEqual(listed["issues"][0]["short_id"], ref)

        shown = kata.kata_run("show", ref=ref)
        self.assertTrue(shown["ok"], shown.get("error"))
        self.assertEqual(shown["data"]["issue"]["short_id"], ref)

        found = kata.kata_run("search", query="integration")
        self.assertTrue(found["ok"], found.get("error"))

        claimed = kata.kata_run("claim", ref=ref, ttl="30m", approved=True)
        self.assertTrue(claimed["ok"], claimed.get("error"))

        commented = kata.kata_run("comment", ref=ref,
                                  body="verified by automated test", approved=True)
        self.assertTrue(commented["ok"], commented.get("error"))

        closed = kata.kata_run(
            "close", ref=ref, approved=True,
            message="kata integration lifecycle verified end to end by unittest",
            evidence="test:python -m unittest tests.test_kata_integration",
        )
        self.assertTrue(closed["ok"], closed.get("error"))

        after = kata.kata_run("show", ref=ref)
        self.assertTrue(after["ok"], after.get("error"))
        self.assertEqual(after["data"]["issue"].get("status"), "closed")

        # real on-disk ledger database exists in the isolated home
        db_files = []
        for dirpath, _dirs, files in os.walk(os.path.join(self.base, "home")):
            db_files += [f for f in files if f.endswith(".db") or "kata" in f.lower()]
        self.assertTrue(db_files, "no kata ledger files written under home")

    @unittest.skipUnless(kata.is_available(), "kata binary not vendored")
    def test_validation_errors_are_honest(self):
        self.assertFalse(kata.kata_run("create", approved=True)["ok"])
        self.assertFalse(kata.kata_run("show", ref="")["ok"])
        self.assertFalse(kata.kata_run("search", query="")["ok"])
        self.assertFalse(kata.kata_run("nope")["ok"])

    def test_missing_binary_degrades_cleanly(self):
        with mock.patch.object(kata, "_bin", return_value=""):
            res = kata.kata_run("version")
            self.assertFalse(res["ok"])
            self.assertIn("kata binary not found", res["error"])

    @unittest.skipUnless(kata.is_available(), "kata binary not vendored")
    def test_registry_tool_is_discoverable_and_parses(self):
        from brain import tool_registry as tr

        self.assertIn("kata", tr.TOOLS)
        spec = tr.TOOLS["kata"]
        self.assertIn("op", spec["params"])
        self.assertIn("approved", spec["params"])
        raw = tr.run_tool("kata", op="info")
        if not isinstance(raw, str):
            raw = json.dumps(raw)
        parsed = json.loads(raw)
        self.assertTrue(parsed["ok"])
        self.assertEqual(parsed["upstream"], "https://github.com/kenn-io/kata")


if __name__ == "__main__":
    unittest.main()
