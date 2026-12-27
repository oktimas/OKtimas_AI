"""A-MEM tests — agiresearch/A-mem MIT native port (repo #9).

Offline, temp-dir state. Zettelkasten notes, linking, evolution, retrieval.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import amem_memory as a


class AMemTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.state = str(Path(self.tmp.name) / "state.json")
        self.audit = str(Path(self.tmp.name) / "audit.jsonl")
        p = patch.dict(os.environ, {
            "OKTIMAS_AMEM_STATE": self.state,
            "OKTIMAS_AMEM_AUDIT": self.audit,
            "OKTIMAS_COGNEE_STATE": str(Path(self.tmp.name) / "cog.json"),
            "OKTIMAS_LANGMEM_STATE": str(Path(self.tmp.name) / "lm.json"),
        })
        p.start()
        self.addCleanup(p.stop)
        self.sys = a.AgenticMemorySystem()

    def test_check_and_stats(self):
        self.assertIn("A-MEM", a.check_view())
        g = self.sys.stats()
        self.assertEqual(g["notes"], 0)
        self.assertEqual(g["license"], "MIT")
        self.assertIn("agiresearch/A-mem", g["source"])

    def test_add_note_structured_attributes(self):
        r = self.sys.add_note("Deep learning neural networks",
                              ["ml", "research"], "Study", "202503021500")
        self.assertTrue(r["ok"])
        self.assertEqual(r["id"], "n00000001")
        note = self.sys.read(r["id"])
        self.assertIn("neural", note["keywords"])
        self.assertEqual(note["tags"], ["ml", "research"])
        self.assertEqual(note["category"], "Study")
        self.assertEqual(note["timestamp"], "202503021500")
        self.assertIn("tokens", note)

    def test_add_validation(self):
        self.assertFalse(self.sys.add_note("x")["ok"])
        self.assertFalse(self.sys.add_note("a" * 100001)["ok"])

    def test_default_timestamp(self):
        r = self.sys.add_note("Some valid note content")
        self.assertEqual(len(self.sys.read(r["id"])["timestamp"]), 12)

    def test_automatic_linking(self):
        self.sys.add_note("Deep learning neural networks", ["ml"], "Study")
        b = self.sys.add_note("Machine learning notes about neural networks",
                              ["ml"], "Work")
        self.assertIn("n00000001", b["links"])
        self.assertGreaterEqual(b["evolved"], 1)
        self.assertEqual(len(self.sys.links()), 2)

    def test_evolution_enriches_neighbour(self):
        a1 = self.sys.add_note("Deep learning neural networks", ["ml"], "Study")
        self.sys.add_note("Machine learning notes about neural networks",
                          ["ai"], "Work")
        nb = self.sys.read(a1["id"])
        self.assertIn("linked to", nb["context"])
        self.assertIn("n00000002", nb["links"])
        self.assertIn("machine", nb["tags"])

    def test_unrelated_notes_no_link(self):
        self.sys.add_note("Deep learning neural networks")
        b = self.sys.add_note("Recipe for banana bread with flour and sugar")
        self.assertEqual(b["links"], [])

    def test_search_agentic(self):
        self.sys.add_note("Deep learning neural networks", ["ml"])
        self.sys.add_note("Hassan prefers Roman Urdu replies", ["user"])
        rows = self.sys.search_agentic("neural networks", 3)
        self.assertTrue(rows)
        self.assertIn("score", rows[0])
        self.assertIn("neural", rows[0]["content"])

    def test_search_empty(self):
        self.assertEqual(self.sys.search_agentic("anything"), [])

    def test_update(self):
        mid = self.sys.add_note("Old content about python")["id"]
        r = self.sys.update(mid, "New content about java", ["code", "jvm"])
        self.assertTrue(r["ok"])
        note = self.sys.read(mid)
        self.assertIn("java", note["content"])
        self.assertEqual(note["tags"], ["code", "jvm"])
        self.assertIn("java", note["tokens"])
        self.assertFalse(self.sys.update("nope", "x")["ok"])

    def test_delete_dry_run_confirm_cleanup(self):
        mid = self.sys.add_note("First note about networks")["id"]
        self.sys.add_note("Second note about networks")
        dry = self.sys.delete(mid)
        self.assertTrue(dry["dry_run"])
        done = self.sys.delete(mid, "yes")
        self.assertTrue(done["ok"])
        self.assertEqual(self.sys.stats()["notes"], 1)
        self.assertFalse(self.sys.links())
        self.assertFalse(self.sys.delete("nope")["ok"])

    def test_explicit_evolve(self):
        self.sys.add_note("Deep learning neural networks", ["ml"])
        self.sys.add_note("Neural network training notes", ["ai"])
        r = self.sys.evolve()
        self.assertTrue(r["ok"])
        self.assertEqual(r["changed"], 2)
        self.assertFalse(self.sys.evolve("nope")["ok"])

    def test_links_filter(self):
        self.sys.add_note("Deep learning neural networks")
        self.sys.add_note("Neural networks training notes")
        self.assertTrue(self.sys.links("n00000001"))
        self.assertEqual(self.sys.links("missing"), [])

    def test_graph_shape(self):
        self.sys.add_note("Deep learning neural networks")
        self.sys.add_note("Neural networks training notes")
        g = self.sys.graph(10)
        self.assertIn("nodes", g)
        self.assertIn("edges", g)
        self.assertEqual(len(g["nodes"]), 2)

    def test_tool_bridge_ops(self):
        self.assertIn("A-MEM", a.tool_amem("check"))
        self.assertIn('"ok": true', a.tool_amem("add", text="Bridge fact", tags="t1,t2"))
        self.assertIn("Bridge fact", a.tool_amem("search", text="Bridge"))
        self.assertIn('"id"', a.tool_amem("read", note_id="n00000001"))
        self.assertIn("changed", a.tool_amem("evolve"))
        self.assertIn("nodes", a.tool_amem("graph"))
        self.assertTrue(a.tool_amem("bogus").startswith("❌"))

    def test_tool_bridge_never_raises(self):
        for op in ("check", "stats", "add", "read", "search", "update",
                   "evolve", "links", "graph", "forget", "audit"):
            with self.subTest(op=op):
                out = a.tool_amem(op, note_id="missing", text="x")
                self.assertIsInstance(out, str)
                self.assertTrue(out)

    def test_command_dispatch(self):
        self.assertIsNone(a.handle_amem_command("mem add hi"))
        self.assertIn("A-MEM", a.handle_amem_command("amem"))
        self.assertIn('"ok": true', a.handle_amem_command(
            "amem add CLI neural networks fact cli,test Study"))
        self.assertIn("CLI", a.handle_amem_command("amem search CLI"))

    def test_audit_written(self):
        self.sys.add_note("Audited note content")
        rows = a.audit_tail()
        self.assertTrue(rows)
        self.assertIn("amem", rows[-1])


if __name__ == "__main__":
    unittest.main()
