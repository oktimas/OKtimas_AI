"""Supermemory tests — supermemoryai/supermemory MIT native port (repo #11).

Offline, temp-dir state. Fact extraction, profiles (static/dynamic), hybrid
search, contradiction resolution, automatic forgetting, bridges.
"""
import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import supermemory_layer as s


class SupermemoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.state = str(Path(self.tmp.name) / "state.json")
        self.audit = str(Path(self.tmp.name) / "audit.jsonl")
        p = patch.dict(os.environ, {
            "OKTIMAS_SUPERMEMORY_STATE": self.state,
            "OKTIMAS_SUPERMEMORY_AUDIT": self.audit,
            "OKTIMAS_COGNEE_STATE": str(Path(self.tmp.name) / "cog.json"),
            "OKTIMAS_LANGMEM_STATE": str(Path(self.tmp.name) / "lm.json"),
        })
        p.start()
        self.addCleanup(p.stop)
        self.cli = s.Supermemory()

    def test_check_and_stats(self):
        self.assertIn("SUPERMEMORY", s.check_view())
        g = self.cli.stats()
        self.assertEqual(g["memories"], 0)
        self.assertEqual(g["license"], "MIT")
        self.assertIn("supermemoryai/supermemory", g["source"])

    def test_add_fact_extraction(self):
        r = self.cli.add("I love TypeScript and prefer functional patterns", "user_123")
        self.assertTrue(r["ok"])
        self.assertGreaterEqual(r["created"], 1)
        self.assertEqual(r["container"], "user_123")
        st = s._load()["memories"][r["ids"][0]]
        self.assertIn("typescript", st["content"].casefold())
        self.assertIn("tokens", st)
        self.assertFalse(self.cli.add("x")["ok"])
        self.assertFalse(self.cli.add("a" * 200001)["ok"])

    def test_container_isolation(self):
        self.cli.add("My name is Hassan", "user_a")
        self.cli.add("My name is Ali", "user_b")
        self.assertEqual(len(self.cli.documents("user_a")), 0)
        self.assertTrue(self.cli.search("Hassan", "user_a"))
        self.assertFalse(self.cli.search("Hassan", "user_b"))

    def test_profile_static_and_dynamic(self):
        self.cli.add("My name is Hassan", "user_1")
        st = s._load()
        for m in st["memories"].values():
            m["created"] = time.time() - 30 * 86400  # older than window
        s._save(st)
        p = self.cli.profile("user_1")
        self.assertTrue(p["profile"]["static"])
        self.assertFalse(p["profile"]["dynamic"])
        self.assertIn("Hassan", p["profile"]["static"][0]["content"])

    def test_profile_dynamic(self):
        self.cli.add("I have an exam tomorrow", "user_1")
        p = self.cli.profile("user_1")
        self.assertTrue(p["profile"]["dynamic"])

    def test_contradiction_resolution(self):
        a = self.cli.add("I like TypeScript", "user_1")
        b = self.cli.add("I don't like TypeScript anymore", "user_1")
        self.assertGreaterEqual(b["superseded"], 1)
        st = s._load()["memories"]
        self.assertTrue(st[a["ids"][0]]["superseded"])
        self.assertEqual(st[a["ids"][0]]["superseded_by"], b["ids"][-1])

    def test_search_memories(self):
        self.cli.add("I prefer Roman Urdu replies", "user_1")
        rows = self.cli.search("Roman Urdu", "user_1", "memories")
        self.assertTrue(rows)
        self.assertEqual(rows[0]["source_type"], "memory")
        self.assertIn("score", rows[0])

    def test_documents_and_hybrid(self):
        self.cli.add("I prefer dark mode", "user_1")
        d = self.cli.add_document("Deployment guide with docker", "user_1", "Deploy")
        self.assertTrue(d["ok"])
        docs = self.cli.documents("user_1")
        self.assertEqual(len(docs), 1)
        self.assertTrue(self.cli.search("deployment", "user_1", "hybrid"))
        self.assertFalse(self.cli.search("deployment", "user_1", "memories"))
        self.assertFalse(self.cli.add_document("x")["ok"])

    def test_context_block(self):
        self.cli.add("My name is Hassan", "user_1")
        ctx = self.cli.context("user_1")
        self.assertIn("SUPERMEMORY CONTEXT", ctx)
        self.assertIn("Hassan", ctx)

    def test_automatic_forgetting(self):
        self.cli.add("Exam on 2020-01-01", "user_1")
        st = s._load()
        for m in st["memories"].values():
            m["expires"] = time.time() - 10
        s._save(st)
        r = self.cli.expire()
        self.assertGreaterEqual(r["removed"], 1)
        self.assertTrue(all(m.get("expired") for m in s._load()["memories"].values()))

    def test_auto_forget_disabled(self):
        self.cli.settings({"auto_forget": False})
        self.cli.add("Exam on 2020-01-01", "user_1")
        st = s._load()
        for m in st["memories"].values():
            m["expires"] = time.time() - 10
        s._save(st)
        self.cli.profile("user_1")
        self.assertFalse(any(m.get("expired") for m in s._load()["memories"].values()))

    def test_extraction_disabled(self):
        self.cli.settings({"extraction": False})
        r = self.cli.add("Random text without any cue words here", "user_1")
        self.assertEqual(r["created"], 1)
        self.assertEqual(s._load()["memories"][r["ids"][0]]["content"],
                         "Random text without any cue words here")

    def test_forget_dry_run_confirm(self):
        mid = self.cli.add("My name is Hassan", "u")["ids"][0]
        dry = self.cli.forget(mid)
        self.assertTrue(dry["dry_run"])
        done = self.cli.forget(mid, "yes")
        self.assertTrue(done["ok"])
        self.assertEqual(self.cli.stats()["memories"], 0)
        self.assertFalse(self.cli.forget("nope")["ok"])

    def test_settings(self):
        st = self.cli.settings()
        self.assertTrue(st["extraction"])
        self.cli.settings({"dynamic_window_days": 3})
        self.assertEqual(self.cli.settings()["dynamic_window_days"], 3)

    def test_tool_bridge_ops(self):
        self.assertIn("SUPERMEMORY", s.tool_supermemory("check"))
        self.assertIn('"ok": true', s.tool_supermemory("add", text="My name is Hassan", container="u"))
        self.assertIn("Hassan", s.tool_supermemory("search", text="Hassan", container="u"))
        self.assertIn("SUPERMEMORY CONTEXT", s.tool_supermemory("context", container="u"))
        self.assertIn("profile", s.tool_supermemory("profile", container="u"))
        self.assertIn("extraction", s.tool_supermemory("settings"))
        self.assertTrue(s.tool_supermemory("bogus").startswith("❌"))

    def test_tool_bridge_never_raises(self):
        for op in ("check", "stats", "add", "profile", "context", "search",
                   "documents", "add_document", "expire", "forget",
                   "settings", "audit"):
            with self.subTest(op=op):
                out = s.tool_supermemory(op, memory_id="missing", text="x")
                self.assertIsInstance(out, str)
                self.assertTrue(out)

    def test_command_dispatch(self):
        self.assertIsNone(s.handle_supermemory_command("mem add hi"))
        self.assertIn("SUPERMEMORY", s.handle_supermemory_command("supermemory"))
        self.assertIn('"ok": true', s.handle_supermemory_command(
            "supermemory add My name is Hassan u"))
        self.assertIn("Hassan", s.handle_supermemory_command(
            "supermemory search Hassan u"))

    def test_audit_written(self):
        self.cli.add("My name is Hassan", "u")
        rows = s.audit_tail()
        self.assertTrue(rows)
        self.assertIn("supermemory", rows[-1])


if __name__ == "__main__":
    unittest.main()
