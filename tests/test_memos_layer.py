"""MemOS tests — MemTensor/MemOS Apache-2.0 native port (repo #8).

Offline, temp-dir state. Covers cubes + isolation, unified add/search/edit/
delete, feedback correction, scheduler queue/drain, tiers/modalities, tool
bridge and dispatcher.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import memos_layer as m


class MemOSTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.state = str(Path(self.tmp.name) / "state.json")
        self.audit = str(Path(self.tmp.name) / "audit.jsonl")
        p = patch.dict(os.environ, {
            "OKTIMAS_MEMOS_STATE": self.state,
            "OKTIMAS_MEMOS_AUDIT": self.audit,
            "OKTIMAS_COGNEE_STATE": str(Path(self.tmp.name) / "cog.json"),
            "OKTIMAS_LANGMEM_STATE": str(Path(self.tmp.name) / "lm.json"),
        })
        p.start()
        self.addCleanup(p.stop)
        self.mos = m.MemOS("hassan")

    # -- basics ---------------------------------------------------------
    def test_check_and_stats(self):
        self.assertIn("MEMOS", m.check_view())
        g = self.mos.stats()
        self.assertEqual(g["cubes"], 0)
        self.assertEqual(g["license"], "Apache-2.0")
        self.assertIn("MemTensor/MemOS", g["source"])

    # -- cubes ----------------------------------------------------------
    def test_create_cube(self):
        r = self.mos.create_cube("Work", "hassan", "work")
        self.assertTrue(r["ok"])
        self.assertEqual(r["cube_id"], "work")
        self.assertEqual(r["owner"], "hassan")
        self.assertFalse(self.mos.create_cube("Work", "hassan", "work")["ok"])

    def test_cube_info_and_list(self):
        self.mos.create_cube("Work", "hassan", "work")
        info = self.mos.cube_info("work")
        self.assertTrue(info["ok"])
        self.assertEqual(info["items"], 0)
        self.assertEqual(len(self.mos.list_cubes("hassan")), 1)
        self.assertFalse(self.mos.cube_info("nope")["ok"])

    def test_visibility(self):
        self.mos.create_cube("Private", "hassan", "priv")
        self.mos.create_cube("Shared", "hassan", "shr", visibility="shared")
        self.assertEqual(len(self.mos.list_cubes("ali")), 1)
        self.assertEqual(self.mos.list_cubes("ali")[0]["cube_id"], "shr")

    def test_write_scope_isolation(self):
        self.mos.create_cube("Private", "hassan", "priv")
        r = self.mos.add("secret note", ["priv"], "ali")
        # cross-user write rejected -> falls back to ali's own auto cube
        self.assertEqual(r["cubes"], ["cube_ali"])
        self.assertEqual(self.mos.cube_info("priv")["items"], 0)

    def test_auto_cube(self):
        r = self.mos.add("first note about project", None, "ali")
        self.assertTrue(r["ok"])
        self.assertEqual(r["cubes"], ["cube_ali"])
        self.assertEqual(self.mos.stats()["cubes"], 1)

    # -- add / tiers ----------------------------------------------------
    def test_add_text_and_dedupe(self):
        self.mos.create_cube("Work", "hassan", "work")
        a = self.mos.add("I like strawberry", ["work"], "hassan")
        b = self.mos.add("I like strawberry", ["work"], "hassan")
        self.assertEqual(a["created"], 1)
        self.assertEqual(b["created"], 0)
        self.assertEqual(self.mos.stats()["memories"], 1)

    def test_add_messages_tiers(self):
        self.mos.create_cube("Work", "hassan", "work")
        r = self.mos.add([
            {"role": "user", "content": "Always cite sources."},
            {"role": "user", "content": "Berlin is the capital of Germany."},
            {"role": "user", "content": "We shipped the login page."},
        ], ["work"], "hassan")
        self.assertEqual(r["created"], 3)
        tiers = self.mos.stats()["tiers"]
        self.assertEqual(tiers["L2"], 1)
        self.assertEqual(tiers["L3"], 1)

    def test_modality_validation(self):
        self.mos.create_cube("Work", "hassan", "work")
        r = self.mos.add("screenshot note", ["work"], "hassan", modality="image")
        mid = r["ids"][0]
        s = m._load()
        self.assertEqual(s["memories"][mid]["modality"], "image")
        bad = self.mos.add("bad modality note", ["work"], "hassan", modality="bogus")
        self.assertEqual(m._load()["memories"][bad["ids"][0]]["modality"], "text")

    # -- retrieval ------------------------------------------------------
    def test_search_and_context(self):
        self.mos.create_cube("Work", "hassan", "work")
        self.mos.add("Hassan prefers Roman Urdu replies", ["work"], "hassan")
        rows = self.mos.search("Roman Urdu", ["work"], "hassan")
        self.assertTrue(rows)
        self.assertIn("score", rows[0])
        self.assertEqual(rows[0]["cube_id"], "work")
        ctx = self.mos.context("Roman Urdu", ["work"], "hassan")
        self.assertIn("MEMOS MEMORY CONTEXT", ctx)
        self.assertIn("Roman Urdu", ctx)

    def test_read_scope(self):
        self.mos.create_cube("Private", "hassan", "priv")
        self.mos.add("private fact about budget", ["priv"], "hassan")
        self.assertTrue(self.mos.search("budget", ["priv"], "hassan"))
        self.assertFalse(self.mos.search("budget", [], "ali"))

    # -- edit / feedback / delete ---------------------------------------
    def test_edit_and_cross_user(self):
        self.mos.create_cube("Work", "hassan", "work")
        mid = self.mos.add("old deadline", ["work"], "hassan")["ids"][0]
        self.assertTrue(self.mos.edit(mid, "new deadline Friday", "hassan")["ok"])
        self.assertIn("Friday", m._load()["memories"][mid]["text"])
        self.assertFalse(self.mos.edit(mid, "hacked", "ali")["ok"])
        self.assertFalse(self.mos.edit("nope", "x")["ok"])

    def test_feedback_replace_and_supplement(self):
        self.mos.create_cube("Work", "hassan", "work")
        mid = self.mos.add("I like strawberry", ["work"], "hassan")["ids"][0]
        a = self.mos.feedback(mid, "actually replace with: I dislike strawberry", "hassan")
        self.assertEqual(a["action"], "replace")
        self.assertIn("dislike", m._load()["memories"][mid]["text"])
        b = self.mos.feedback(mid, "also likes cream", "hassan")
        self.assertEqual(b["action"], "supplement")
        self.assertEqual(self.mos.stats()["feedback"], 2)
        self.assertFalse(self.mos.feedback(mid, "x")["ok"])

    def test_delete_dry_run_confirm(self):
        self.mos.create_cube("Work", "hassan", "work")
        mid = self.mos.add("temporary note", ["work"], "hassan")["ids"][0]
        dry = self.mos.delete(mid)
        self.assertTrue(dry["dry_run"])
        self.assertEqual(self.mos.stats()["memories"], 1)
        done = self.mos.delete(mid, "yes")
        self.assertTrue(done["ok"])
        self.assertEqual(self.mos.stats()["memories"], 0)
        self.assertEqual(self.mos.cube_info("work")["items"], 0)

    # -- scheduler ------------------------------------------------------
    def test_async_schedule_drain(self):
        self.mos.create_cube("Work", "hassan", "work")
        r = self.mos.add("queued fact", ["work"], "hassan", async_mode="async")
        self.assertTrue(r["scheduled"])
        self.assertEqual(self.mos.stats()["queued"], 1)
        self.assertEqual(self.mos.scheduler_stats()["queued"], 1)
        d = self.mos.drain()
        self.assertEqual(d["done"], 1)
        self.assertEqual(d["remaining"], 0)
        self.assertTrue(self.mos.search("queued fact", ["work"], "hassan"))

    # -- export / bridges -----------------------------------------------
    def test_export_shape(self):
        self.mos.create_cube("Work", "hassan", "work")
        self.mos.add("exportable fact", ["work"], "hassan")
        e = self.mos.export()
        self.assertIn("cubes", e)
        self.assertIn("memories", e)
        self.assertEqual(len(e["memories"]), 1)

    def test_tool_bridge_ops(self):
        self.assertIn("MEMOS", m.tool_memos("check"))
        self.assertIn('"ok": true', m.tool_memos("create_cube", text="T", user_id="hassan"))
        self.assertIn('"ok": true', m.tool_memos("add", text="bridge fact", cube_id="t", user_id="hassan"))
        self.assertIn("bridge fact", m.tool_memos("search", query="bridge", cube_id="t", user_id="hassan"))
        self.assertIn("MEMOS MEMORY CONTEXT", m.tool_memos(
            "context", query="bridge", cube_id="t", user_id="hassan"))
        self.assertIn("cube_id", m.tool_memos("cubes", user_id="hassan"))
        self.assertIn("queued", m.tool_memos("schedule"))
        self.assertTrue(m.tool_memos("bogus").startswith("❌"))

    def test_tool_bridge_never_raises(self):
        for op in ("check", "stats", "cubes", "create_cube", "cube", "add",
                   "search", "context", "edit", "feedback", "forget",
                   "schedule", "drain", "export", "audit"):
            with self.subTest(op=op):
                out = m.tool_memos(op, memory_id="missing", query="x")
                self.assertIsInstance(out, str)
                self.assertTrue(out)

    def test_command_dispatch(self):
        self.assertIsNone(m.handle_memos_command("mem add hi"))
        self.assertIn("MEMOS", m.handle_memos_command("memos"))
        self.assertIn('"ok": true', m.handle_memos_command(
            "memos create_cube CLI hassan"))
        self.assertIn('"ok": true', m.handle_memos_command(
            "memos add CLI fact --cube cli --user hassan"))
        self.assertIn("CLI fact", m.handle_memos_command("memos search CLI cli"))

    def test_audit_written(self):
        self.mos.create_cube("Work", "hassan", "work")
        self.mos.add("audited fact", ["work"], "hassan")
        rows = m.audit_tail()
        self.assertTrue(rows)
        self.assertIn("memos", rows[-1])


if __name__ == "__main__":
    unittest.main()
