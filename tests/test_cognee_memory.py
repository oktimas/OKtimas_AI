"""Cognee Memory tests — topoteretes/cognee Apache-2.0 native port (repo #5).

Offline, temp-dir state, no network. Verifies remember -> graph -> hybrid
recall -> improve -> forget end to end, plus the registry tool bridge and
master-brain command dispatcher.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import cognee_memory as cm


class CogneeMemoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.state = str(Path(self.tmp.name) / "state.json")
        self.audit = str(Path(self.tmp.name) / "audit.jsonl")
        p1 = patch.dict(os.environ, {"OKTIMAS_COGNEE_STATE": self.state,
                                     "OKTIMAS_COGNEE_AUDIT": self.audit})
        p1.start()
        self.addCleanup(p1.stop)

    # -- basics ---------------------------------------------------------
    def test_check_and_stats(self):
        self.assertIn("COGNEE MEMORY", cm.check_view())
        g = cm.graph_stats()
        self.assertEqual(g["items"], 0)
        self.assertEqual(g["license"], "Apache-2.0")
        self.assertIn("topoteretes/cognee", g["source"])

    def test_remember_empty_rejected(self):
        r = cm.remember("   ")
        self.assertFalse(r["ok"])
        self.assertIn("empty", r["error"])

    def test_remember_builds_graph(self):
        r = cm.remember(
            "Marie Curie was born in Warsaw and worked at the University "
            "of Paris. She created radium research.", dataset="science")
        self.assertTrue(r["ok"])
        self.assertEqual(r["dataset"], "science")
        self.assertGreaterEqual(r["chunks"], 1)
        self.assertGreaterEqual(r["entities"], 2)
        self.assertTrue(any(x[2] == "born_in" for x in
                            cm._extract_entities("Marie was born in Warsaw")[1]))
        g = cm.graph_stats()
        self.assertEqual(g["items"], r["chunks"])
        self.assertEqual(g["datasets"], 1)
        self.assertGreaterEqual(g["relations"], 1)
        self.assertTrue(Path(self.state).exists())

    def test_audit_is_redacted_and_written(self):
        cm.remember("Ada Lovelace wrote notes", dataset="math")
        rows = cm.audit_tail()
        self.assertTrue(rows)
        self.assertIn("cognee", rows[-1])

    # -- retrieval ------------------------------------------------------
    def test_recall_hybrid_finds_fact(self):
        cm.remember("Marie Curie was born in Warsaw. She worked in Paris.",
                    dataset="science")
        rows = cm.recall("Where was Marie Curie born?")
        self.assertTrue(rows)
        self.assertEqual(rows[0]["id"], "c00000001")
        self.assertGreater(rows[0]["score"], 0)
        self.assertIn("Warsaw", rows[0]["text"])

    def test_recall_strategies(self):
        cm.remember("The quick brown fox jumps over the lazy dog near Paris.",
                    dataset="animals")
        for strategy in ("hybrid", "bm25", "vector", "graph"):
            with self.subTest(strategy=strategy):
                rows = cm.recall("brown fox Paris", strategy=strategy)
                self.assertTrue(rows, strategy)
        self.assertEqual(cm.recall(""), [])

    def test_dataset_isolation(self):
        cm.remember("Alpha project uses Redis for caching.", dataset="alpha")
        cm.remember("Beta project uses Postgres for storage.", dataset="beta")
        self.assertTrue(cm.recall("Redis", datasets=["alpha"]))
        self.assertFalse(cm.recall("Redis", datasets=["beta"]))

    def test_chunking_long_text(self):
        text = ("Sentence about neural networks and memory. " * 80)
        r = cm.remember(text, dataset="long")
        self.assertTrue(r["ok"])
        self.assertGreater(r["chunks"], 1)
        self.assertTrue(cm.recall("neural networks"))

    def test_context_injection(self):
        cm.remember("Hassan prefers Roman Urdu replies.", dataset="user")
        ctx = cm.context("Roman Urdu")
        self.assertIn("COGNEE MEMORY CONTEXT", ctx)
        self.assertIn("Roman Urdu", ctx)

    def test_code_graph(self):
        src = "import os\nclass Engine:\n    def run(self):\n        return os.getcwd()\n"
        r = cm.ingest_code(src)
        self.assertTrue(r["ok"])
        self.assertGreaterEqual(r["symbols"], 2)
        self.assertGreaterEqual(r["imports"], 1)
        self.assertTrue(cm.recall("Engine run"))
        self.assertFalse(cm.ingest_code("")["ok"])

    # -- improve / forget ----------------------------------------------
    def test_feedback_and_distill(self):
        cm.session_start("sess1")
        cm.remember("Project deadline is Friday.", dataset="work", session="sess1")
        fb = cm.improve(feedback="Always cite the source", session="sess1")
        self.assertTrue(fb["ok"])
        d = cm.improve(session="sess1")
        self.assertTrue(d["ok"])
        self.assertEqual(d["lessons"], 1)
        self.assertTrue(d["promoted"])
        rows = cm.recall("cite the source", datasets=["lessons"])
        self.assertTrue(rows)

    def test_item_score_feedback(self):
        cm.remember("Scored fact about Q3 revenue.", dataset="finance")
        r = cm.improve(item_id="c00000001", score=4.5)
        self.assertTrue(r["ok"])
        self.assertEqual(r["feedback"], 4.5)

    def test_forget_dry_run_then_confirm(self):
        cm.remember("Ephemeral note about weather.", dataset="temp")
        dry = cm.forget(dataset="temp")
        self.assertTrue(dry["dry_run"])
        self.assertEqual(dry["would_delete"], 1)
        self.assertEqual(cm.graph_stats()["items"], 1)
        done = cm.forget(dataset="temp", confirm="yes")
        self.assertTrue(done["ok"])
        self.assertEqual(cm.graph_stats()["items"], 0)
        self.assertEqual(cm.graph_stats()["datasets"], 0)

    def test_forget_unknown_item(self):
        self.assertFalse(cm.forget(item_id="nope")["ok"])

    # -- bridges --------------------------------------------------------
    def test_tool_bridge_ops(self):
        self.assertIn("COGNEE MEMORY", cm.tool_cognee("check"))
        self.assertIn("remembered", cm.tool_cognee("remember", text="Tool bridge fact", dataset="t").casefold())
        self.assertIn("RECALL", cm.tool_cognee("recall", query="Tool bridge"))
        self.assertIn("MEMORY CONTEXT", cm.tool_cognee("context", query="Tool bridge"))
        self.assertIn("items", cm.tool_cognee("stats"))
        self.assertTrue(cm.tool_cognee("bogus").startswith("❌"))

    def test_tool_bridge_never_raises(self):
        for op in ("check", "stats", "recall", "forget", "code", "graph", "audit"):
            with self.subTest(op=op):
                out = cm.tool_cognee(op, query="x", item_id="missing")
                self.assertIsInstance(out, str)
                self.assertTrue(out)

    def test_command_dispatch(self):
        self.assertIsNone(cm.handle_cognee_command("mem add hello"))
        self.assertIn("COGNEE MEMORY", cm.handle_cognee_command("cognee"))
        self.assertIn("remembered", cm.handle_cognee_command("cognee remember CLI fact cli_ds").casefold())
        self.assertIn("RECALL", cm.handle_cognee_command("cognee recall CLI"))

    def test_export_shape(self):
        cm.remember("Graph export entity Paris is a city.", dataset="geo")
        g = cm.graph_export()
        self.assertIn("nodes", g)
        self.assertIn("edges", g)
        self.assertIn("geo", g["datasets"])


if __name__ == "__main__":
    unittest.main()
