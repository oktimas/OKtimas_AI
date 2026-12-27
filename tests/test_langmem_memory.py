"""LangMem tests — langchain-ai/langmem MIT native port (repo #6).

Offline, temp-dir state. Covers the three memory kinds, hot-path tool
factories, background extraction/consolidation/reflection, namespace
isolation, registry bridge and command dispatcher.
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

from brain import langmem_memory as lm


class LangMemTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.state = str(Path(self.tmp.name) / "state.json")
        self.audit = str(Path(self.tmp.name) / "audit.jsonl")
        p = patch.dict(os.environ, {"OKTIMAS_LANGMEM_STATE": self.state,
                                    "OKTIMAS_LANGMEM_AUDIT": self.audit})
        p.start()
        self.addCleanup(p.stop)

    # -- basics ---------------------------------------------------------
    def test_check_and_stats(self):
        self.assertIn("LANGMEM", lm.check_view())
        g = lm.graph_stats()
        self.assertEqual(g["memories"], 0)
        self.assertEqual(g["license"], "MIT")
        self.assertIn("langchain-ai/langmem", g["source"])

    def test_add_and_duplicate(self):
        r1 = lm.add_memory("Hassan prefers Roman Urdu", "semantic", "user/hassan")
        r2 = lm.add_memory("Hassan prefers Roman Urdu", "semantic", "user/hassan")
        self.assertTrue(r1["ok"])
        self.assertEqual(r1["id"], "m00000001")
        self.assertTrue(r2["duplicate"])
        self.assertEqual(r2["uses"], 1)
        self.assertEqual(lm.graph_stats()["memories"], 1)

    def test_kind_validation(self):
        r = lm.add_memory("Some fact", "bogus-kind")
        self.assertTrue(r["ok"])
        self.assertEqual(r["kind"], "semantic")
        self.assertFalse(lm.add_memory("x")["ok"])
        self.assertFalse(lm.add_memory("a" * 100001)["ok"])

    def test_get_update_delete(self):
        mid = lm.add_memory("Old fact about project", "semantic")["id"]
        self.assertIn("Old fact", lm.get_memory(mid)["text"])
        up = lm.update_memory(mid, "New fact about project")
        self.assertTrue(up["ok"])
        self.assertIn("New fact", lm.get_memory(mid)["text"])
        self.assertFalse(lm.update_memory("nope", "x")["ok"])
        self.assertTrue(lm.delete_memory(mid)["ok"])
        self.assertIsNone(lm.get_memory(mid))
        self.assertFalse(lm.delete_memory(mid)["ok"])

    # -- retrieval ------------------------------------------------------
    def test_search_memory(self):
        lm.add_memory("Hassan prefers Roman Urdu replies", "semantic", "user")
        lm.add_memory("Always cite sources in answers", "procedural", "agent")
        rows = lm.search_memory("Roman Urdu", "user")
        self.assertTrue(rows)
        self.assertEqual(rows[0]["namespace"], "user")
        self.assertEqual(lm.search_memory("cite sources", "agent")[0]["kind"], "procedural")

    def test_namespace_isolation(self):
        lm.add_memory("Alpha uses Redis", "semantic", "alpha")
        lm.add_memory("Beta uses Postgres", "semantic", "beta")
        self.assertTrue(lm.search_memory("Redis", "alpha"))
        self.assertFalse(lm.search_memory("Redis", "beta"))
        self.assertEqual(len(lm.list_memories("", "alpha")), 1)

    def test_namespace_slug_safety(self):
        r = lm.add_memory("safe test", "semantic", "../bad//ns")
        self.assertTrue(r["ok"])
        self.assertNotIn("..", r["namespace"])

    def test_hot_path_context(self):
        lm.add_memory("Always verify before shipping", "procedural", "agent")
        ctx = lm.hot_path_context("verify shipping", "agent")
        self.assertIn("LANGMEM MEMORY CONTEXT", ctx)
        self.assertIn("verify", ctx)

    # -- background manager --------------------------------------------
    def test_extract_three_kinds(self):
        conv = [
            {"role": "user", "content": "Remember that I prefer dark mode."},
            {"role": "user", "content": "We shipped login page v2 on Friday."},
            {"role": "user", "content": "Never store API keys in chat."},
        ]
        r = lm.extract_from_conversation(conv, "agent/ali")
        self.assertTrue(r["ok"])
        self.assertGreaterEqual(r["extracted"], 3)
        kinds = set(r["by_kind"])
        self.assertTrue({"semantic", "procedural", "episodic"}.issubset(kinds))
        self.assertFalse(any("Always" in m["text"] for m in lm.list_memories("", "agent/ali")))

    def test_extract_from_raw_string(self):
        r = lm.extract_from_conversation("I like tea. Always use metric units.", "user")
        self.assertTrue(r["ok"])
        self.assertGreaterEqual(r["extracted"], 2)

    def test_extract_from_json_string(self):
        payload = json.dumps([{"role": "user", "content": "My name is Hassan."}])
        r = lm.extract_from_conversation(payload, "user")
        self.assertTrue(r["ok"])
        self.assertTrue(lm.search_memory("Hassan", "user"))

    def test_consolidate_dedupe(self):
        # add_memory() already dedupes on insert — seed two raw duplicates to
        # exercise the background consolidation branch explicitly.
        s = lm._load()
        base = {"kind": "procedural", "text": "Unique alpha rule",
                "namespace": "ns", "source": "legacy", "uses": 0,
                "tokens": ["unique", "alpha", "rule"],
                "created": time.time()}
        s["memories"]["xA"] = dict(base, id="xA", updated=1)
        s["memories"]["xB"] = dict(base, id="xB", updated=2)
        lm._save(s)
        lm.add_memory("Another distinct fact", "semantic", "ns")
        r = lm.consolidate("ns")
        self.assertTrue(r["ok"])
        self.assertGreaterEqual(r["merged"], 1)
        self.assertEqual(lm.graph_stats()["memories"], 2)

    def test_consolidate_promotes_episodes(self):
        for word in ("alpha", "beta", "gamma"):
            lm.add_memory(f"Episode about {word} feature shipped", "episodic", "ns")
        r = lm.consolidate("ns")
        self.assertTrue(r["ok"])
        self.assertEqual(r["promoted"], 1)
        self.assertTrue(lm.search_memory("Lesson from recent episodes", "ns"))

    def test_reflect_kind_selection(self):
        a = lm.reflect("Always verify outputs", "agent")
        b = lm.reflect("Users like short answers", "agent")
        self.assertEqual(a["kind"], "procedural")
        self.assertEqual(b["kind"], "semantic")
        self.assertFalse(lm.reflect("x")["ok"])

    # -- tool factories / bridges --------------------------------------
    def test_tool_factories(self):
        man = lm.create_manage_memory_tool("factory")
        srch = lm.create_search_memory_tool("factory")
        self.assertEqual(man["name"], "manage_memory")
        self.assertEqual(srch["name"], "search_memory")
        self.assertTrue(callable(man["callable"]))
        made = man["callable"]("create", text="Factory-made memory", kind="semantic")
        self.assertTrue(made["ok"])
        self.assertTrue(srch["callable"]("Factory-made"))

    def test_tool_bridge_ops(self):
        self.assertIn("LANGMEM", lm.tool_langmem("check"))
        self.assertIn('"ok": true', lm.tool_langmem("add", text="Bridge fact"))
        self.assertIn("Bridge fact", lm.tool_langmem("search", query="Bridge"))
        self.assertIn("LANGMEM MEMORY CONTEXT", lm.tool_langmem("context", query="Bridge"))
        self.assertIn("memories", lm.tool_langmem("stats"))
        self.assertIn("DRY-RUN", lm.tool_langmem("delete", memory_id="m00000001"))
        self.assertTrue(lm.tool_langmem("bogus").startswith("❌"))

    def test_tool_bridge_never_raises(self):
        for op in ("check", "stats", "namespaces", "list", "get", "update",
                   "delete", "search", "extract", "consolidate", "reflect",
                   "tools", "audit"):
            with self.subTest(op=op):
                out = lm.tool_langmem(op, memory_id="missing", query="x")
                self.assertIsInstance(out, str)
                self.assertTrue(out)

    def test_command_dispatch(self):
        self.assertIsNone(lm.handle_langmem_command("mem add hello"))
        self.assertIn("LANGMEM", lm.handle_langmem_command("langmem"))
        self.assertIn('"ok": true', lm.handle_langmem_command(
            "langmem add CLI fact --kind semantic --ns user"))
        self.assertIn("CLI fact", lm.handle_langmem_command(
            "langmem search CLI user"))

    def test_audit_written(self):
        lm.add_memory("Audited fact", "semantic")
        rows = lm.audit_tail()
        self.assertTrue(rows)
        self.assertIn("langmem", rows[-1])


if __name__ == "__main__":
    unittest.main()
