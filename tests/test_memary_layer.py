"""Memary tests — kingjulio8238/Memary MIT native port (repo #10).

Offline, temp-dir state. Memory Stream, Entity Knowledge Store, KG recursive /
multi-hop retrieval, agent query + writeback, personas, bridges.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import memary_layer as m


class MemaryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.state = str(Path(self.tmp.name) / "state.json")
        self.audit = str(Path(self.tmp.name) / "audit.jsonl")
        p = patch.dict(os.environ, {
            "OKTIMAS_MEMARY_STATE": self.state,
            "OKTIMAS_MEMARY_AUDIT": self.audit,
            "OKTIMAS_COGNEE_STATE": str(Path(self.tmp.name) / "cog.json"),
            "OKTIMAS_LANGMEM_STATE": str(Path(self.tmp.name) / "lm.json"),
        })
        p.start()
        self.addCleanup(p.stop)

    def test_check_and_stats(self):
        self.assertIn("MEMARY", m.check_view())
        g = m.stats()
        self.assertEqual(g["stream"], 0)
        self.assertEqual(g["license"], "MIT")
        self.assertIn("kingjulio8238/Memary", g["source"])

    def test_memory_stream(self):
        r = m.add_memory(["Marie Curie", "Warsaw", "Marie Curie"], "test")
        self.assertTrue(r["ok"])
        self.assertEqual(r["added"], 3)
        rows = m.get_memory(10)
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["entity"], "Marie Curie")
        self.assertFalse(m.add_memory([])["ok"])

    def test_entity_knowledge_store(self):
        m.add_memory(["Marie Curie", "Marie Curie", "Warsaw"])
        rows = m.entity_store(10)
        self.assertEqual(rows[0]["entity"], "Marie Curie")
        self.assertEqual(rows[0]["count"], 2)
        self.assertIn("relevance", rows[0])
        self.assertIn("recency", rows[0])

    def test_themes_and_categories(self):
        m.add_memory(["Python", "Neural Network", "Hassan"])
        th = m.themes()
        self.assertIn("technical", th)
        self.assertIn("personal", th)

    def test_timeline(self):
        m.add_memory(["Alpha", "Beta"])
        lines = m.timeline(5)
        self.assertEqual(len(lines), 2)
        self.assertIn("Alpha", lines[0])

    def test_kg_add_orientation(self):
        r = m.kg_add("Marie Curie was born in Warsaw.")
        self.assertTrue(r["ok"])
        kg = m.kg_stats()
        self.assertGreaterEqual(kg["node_count"], 2)
        edges = kg["edges"]
        self.assertTrue(any(e["rel"] == "born_in" and
                            e["src"] == "Marie Curie" for e in edges))

    def test_kg_add_dedupe(self):
        m.kg_add("Marie Curie was born in Warsaw.")
        m.kg_add("Marie Curie was born in Warsaw.")
        self.assertEqual(m.kg_stats()["edge_count"], 1)

    def test_recursive_retrieval(self):
        m.kg_add("Marie Curie was born in Warsaw and worked in Paris.")
        r = m.recursive_retrieval("Marie Curie Warsaw", depth=2)
        self.assertIn("entities", r)
        self.assertTrue(r["edges"])
        self.assertIn("--[", r["context"])

    def test_recursive_no_match(self):
        r = m.recursive_retrieval("unknown entity")
        self.assertIn("Koi KG match", r["context"])

    def test_multi_hop(self):
        m.kg_add("Marie Curie was born in Warsaw. She worked in Paris.")
        r = m.multi_hop(["Marie Curie", "Paris"], depth=2)
        self.assertEqual(len(r["queries"]), 2)
        self.assertTrue(r["nodes"])

    def test_query_end_to_end(self):
        r = m.query("Marie Curie was born in Warsaw and worked in Paris.")
        self.assertTrue(r["ok"])
        self.assertIn("Marie Curie", r["answer"])
        self.assertTrue(r["entities"])
        self.assertEqual(len(m.rewind(10)), 1)
        self.assertGreaterEqual(m.kg_stats()["edge_count"], 1)

    def test_query_no_writeback(self):
        m.query("Marie Curie was born in Warsaw.", writeback=False)
        self.assertEqual(m.kg_stats()["edge_count"], 0)
        self.assertEqual(len(m.rewind(10)), 1)

    def test_query_validation(self):
        self.assertFalse(m.query("x")["ok"])
        self.assertFalse(m.query("a" * 100001)["ok"])

    def test_context_window(self):
        m.add_memory(["Neural", "Python"])
        m.kg_add("Marie Curie was born in Warsaw.")
        ctx = m.context("Marie Curie", 3)
        self.assertIn("MEMARY CONTEXT WINDOW", ctx)
        self.assertIn("[persona-system]", ctx)
        self.assertIn("[top entities]", ctx)

    def test_summarize_and_rewind(self):
        m.query("Hassan likes neural networks.")
        m.query("Hassan prefers Roman Urdu.")
        s = m.summarize(5)
        self.assertIn("Summarized past conversation", s)
        self.assertEqual(len(m.rewind(2)), 2)

    def test_personas(self):
        r = m.set_persona("system", "Be concise and local-first.")
        self.assertEqual(r["kind"], "system")
        s = m._load()["personas"]["system"]
        self.assertEqual(s, "Be concise and local-first.")
        self.assertFalse(m.set_persona("user", "x")["ok"])

    def test_tool_bridge_ops(self):
        self.assertIn("MEMARY", m.tool_memary("check"))
        self.assertIn('"ok": true', m.tool_memary("add", text="Marie Curie born in Warsaw"))
        self.assertIn("Marie Curie", m.tool_memary("entities"))
        self.assertIn('"ok": true', m.tool_memary("query", text="Neural networks help agents"))
        self.assertIn("MEMARY CONTEXT WINDOW", m.tool_memary("context", text="neural"))
        self.assertIn("nodes", m.tool_memary("kg"))
        self.assertTrue(m.tool_memary("bogus").startswith("❌"))

    def test_tool_bridge_never_raises(self):
        for op in ("check", "stats", "stream", "entities", "themes",
                   "timeline", "kg", "recursive", "multihop", "add",
                   "query", "context", "summarize", "rewind", "persona",
                   "audit"):
            with self.subTest(op=op):
                out = m.tool_memary(op, text="x")
                self.assertIsInstance(out, str)
                self.assertTrue(out)

    def test_command_dispatch(self):
        self.assertIsNone(m.handle_memary_command("mem add hi"))
        self.assertIn("MEMARY", m.handle_memary_command("memary"))
        self.assertIn('"ok": true', m.handle_memary_command(
            "memary query Marie Curie was born in Warsaw"))
        self.assertIn("Marie Curie", m.handle_memary_command("memary entities"))

    def test_audit_written(self):
        m.add_memory(["Audited entity"])
        rows = m.audit_tail()
        self.assertTrue(rows)
        self.assertIn("memary", rows[-1])


if __name__ == "__main__":
    unittest.main()
