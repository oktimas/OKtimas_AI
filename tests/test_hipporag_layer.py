"""HippoRAG tests — OSU-NLP-Group/HippoRAG MIT native port (repo #63).

Offline, temp-dir state. OpenIE triples, graph construction, Personalized
PageRank retrieval, extractive QA, manifest safety, delete/reset confirm,
registry tool, and command route.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import hipporag_layer as h


class HippoRAGTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.state = str(Path(self.tmp.name) / "state.json")
        self.audit = str(Path(self.tmp.name) / "audit.jsonl")
        p = patch.dict(os.environ, {
            "OKTIMAS_HIPPORAG_STATE": self.state,
            "OKTIMAS_HIPPORAG_AUDIT": self.audit,
            "OKTIMAS_COGNEE_STATE": str(Path(self.tmp.name) / "cog.json"),
        })
        p.start()
        self.addCleanup(p.stop)

    def _docs(self):
        return [
            "Hassan studies neural networks. Neural networks help long term memory.",
            "HippoRAG is a memory framework. It uses a knowledge graph and PageRank.",
            "Banana bread needs flour, sugar and butter.",
        ]

    # ---------- metadata ----------
    def test_info_and_availability(self):
        self.assertTrue(h.is_available())
        info = h.hipporag_get_info()
        self.assertEqual(info["license"], "MIT")
        self.assertIn("OSU-NLP-Group/HippoRAG", info["source"])
        self.assertIn("tool_hipporag", info["functions"])

    def test_check_view_and_stats_initial(self):
        self.assertIn("HIPPORAG LAYER", h.check_view())
        s = h.stats()
        self.assertEqual(s["passages"], 0)
        self.assertEqual(s["entities"], 0)
        self.assertEqual(s["license"], "MIT")
        self.assertTrue(s["offline"])

    # ---------- indexing ----------
    def test_index_strings(self):
        r = h.index(self._docs())
        self.assertTrue(r["ok"])
        self.assertEqual(r["added"], 3)
        self.assertEqual(r["skipped"], 0)
        self.assertEqual(h.stats()["passages"], 3)

    def test_dedupe_by_normalized_text(self):
        h.index(["Deep learning neural networks help memory."])
        r = h.index(["  Deep   learning   neural networks help memory. "])
        self.assertEqual(r["added"], 0)
        self.assertEqual(r["skipped"], 1)

    def test_index_dicts_with_source(self):
        r = h.index([{"text": "Ada created the analyzer engine.", "source": "history"}],
                    source="fallback")
        self.assertEqual(r["added"], 1)
        rows = h.retrieve("Ada analyzer", top_k=3)
        self.assertEqual(rows[0]["source"], "history")

    def test_index_builds_triples_and_entities(self):
        h.index(["Hassan studies neural networks. Neural networks help memory."])
        s = h.stats()
        self.assertGreater(s["entities"], 0)
        self.assertGreater(s["triples"], 0)
        self.assertIn("Hassan", [e["display"] for e in h.entities(20)])

    def test_index_validation(self):
        with self.assertRaises(h.HippoRAGError):
            h.index("not a list")
        with self.assertRaises(h.HippoRAGError):
            h.index([])
        with self.assertRaises(h.HippoRAGError):
            h.index(["a" * (h.MAX_PASSAGE + 1)])

    def test_persistence(self):
        h.index(self._docs())
        s = h._load()
        self.assertEqual(len(s["passages"]), 3)
        self.assertEqual(s["manifest"], h.MANIFEST)

    # ---------- retrieval ----------
    def test_retrieve_finds_relevant_passage(self):
        h.index(self._docs())
        rows = h.retrieve("neural networks memory", top_k=3)
        self.assertTrue(rows)
        self.assertIn("neural networks", rows[0]["text"])
        self.assertGreater(rows[0]["score"], 0)

    def test_retrieve_multi_hop_via_graph(self):
        h.index([
            "Hassan studies HippoRAG.",
            "HippoRAG uses a knowledge graph.",
            "Knowledge graph supports memory.",
        ])
        rows = h.retrieve("Hassan memory", top_k=3)
        self.assertTrue(rows)
        self.assertTrue(any("Hassan" in r["text"] for r in rows))

    def test_retrieve_lexical_mode(self):
        h.index(self._docs())
        rows = h.retrieve("banana bread", top_k=2, mode="lexical")
        self.assertTrue(rows)
        self.assertEqual(rows[0]["ppr"], 0.0)
        self.assertEqual(rows[0]["why"], "lexical")

    def test_retrieve_empty_index(self):
        self.assertEqual(h.retrieve("anything"), [])

    def test_retrieve_validation(self):
        h.index(self._docs())
        with self.assertRaises(h.HippoRAGError):
            h.retrieve("   ")
        with self.assertRaises(h.HippoRAGError):
            h.retrieve("x", top_k=0)
        with self.assertRaises(h.HippoRAGError):
            h.retrieve("x", top_k=h.MAX_K + 1)

    def test_retrieve_deterministic(self):
        h.index(self._docs())
        a = h.retrieve("neural networks", top_k=3)
        b = h.retrieve("neural networks", top_k=3)
        self.assertEqual(a, b)

    # ---------- QA / introspection ----------
    def test_rag_qa(self):
        h.index(self._docs())
        r = h.rag_qa("memory", top_k=2)
        self.assertTrue(r["ok"])
        self.assertTrue(r["answer"])
        self.assertEqual(len(r["sources"]), 2)
        self.assertIn("score", r["sources"][0])

    def test_rag_qa_empty(self):
        r = h.rag_qa("anything")
        self.assertFalse(r["ok"])

    def test_entities_triples_graph(self):
        h.index(self._docs())
        ents = h.entities(10)
        self.assertTrue(ents)
        self.assertIn("count", ents[0])
        tris = h.triples(10)
        self.assertTrue(tris)
        self.assertIn("r", tris[0])
        g = h.graph(10)
        self.assertGreater(g["nodes"], 0)
        self.assertGreater(g["edges"], 0)
        self.assertIn("top", g)

    def test_k_validation(self):
        for fn in (h.entities, h.triples, h.graph):
            with self.assertRaises(h.HippoRAGError):
                fn(0)

    # ---------- destructive ops ----------
    def test_delete_dry_run_then_confirm(self):
        h.index(self._docs())
        pid = sorted(h._load()["passages"])[0]
        dry = h.delete(passage_id=pid)
        self.assertFalse(dry["ok"])
        self.assertTrue(dry["dry_run"])
        self.assertEqual(h.stats()["passages"], 3)
        done = h.delete(passage_id=pid, confirm="yes")
        self.assertTrue(done["ok"])
        self.assertEqual(h.stats()["passages"], 2)

    def test_delete_by_source(self):
        h.index(["Alpha passage one.", "Beta passage two."], source="book-a")
        h.index(["Gamma passage three."], source="book-b")
        r = h.delete(source="book-a", confirm="yes")
        self.assertEqual(r["deleted"], 2)
        self.assertEqual(h.stats()["passages"], 1)

    def test_reset_guard(self):
        h.index(self._docs())
        dry = h.reset()
        self.assertTrue(dry["dry_run"])
        self.assertEqual(h.stats()["passages"], 3)
        done = h.reset(confirm="yes")
        self.assertTrue(done["ok"])
        self.assertEqual(h.stats()["passages"], 0)

    def test_audit_rows(self):
        h.index(["Audit me please."])
        rows = h.audit(10)
        self.assertTrue(rows)
        self.assertEqual(rows[-1]["tool"], "hipporag")

    # ---------- safety ----------
    def test_manifest_mismatch_rejected(self):
        bad = h._blank()
        bad["manifest"]["extraction"] = "different-version"
        Path(self.state).write_text(json.dumps(bad), encoding="utf-8")
        with self.assertRaises(h.HippoRAGError) as ctx:
            h.index(["hello world"])
        self.assertEqual(ctx.exception.code, "manifest_mismatch")

    def test_verify(self):
        before = h.stats()["passages"]
        r = h.verify()
        self.assertTrue(r["ok"])
        self.assertTrue(r["stdlib_only"])
        self.assertEqual(h.stats()["passages"], before)

    # ---------- registry tool ----------
    def test_tool_check_and_stats(self):
        r = h.tool_hipporag("check")
        self.assertTrue(r["ok"])
        self.assertIn("HIPPORAG", r["view"])
        self.assertEqual(h.tool_hipporag("stats")["license"], "MIT")

    def test_tool_index_json(self):
        payload = [{"text": "Tensors enable gradient flow.", "source": "ml"}]
        r = h.tool_hipporag("index", text=json.dumps(payload))
        self.assertEqual(r["added"], 1)
        self.assertTrue(h.tool_hipporag("retrieve", query="gradient flow")["rows"])
        self.assertEqual(len(h.tool_hipporag("retrieve", query="gradient", top_k=2)["rows"]), 1)

    def test_tool_retrieve_and_qa(self):
        h.index(self._docs())
        r = h.tool_hipporag("retrieve", query="memory", top_k=2)
        self.assertEqual(len(r["rows"]), 2)
        self.assertIn("view", r)
        q = h.tool_hipporag("qa", query="memory", top_k=1)
        self.assertTrue(q["ok"])

    def test_tool_introspection_ops(self):
        h.index(self._docs())
        self.assertTrue(h.tool_hipporag("entities")["rows"])
        self.assertTrue(h.tool_hipporag("triples")["rows"])
        self.assertGreater(h.tool_hipporag("graph")["nodes"], 0)
        self.assertTrue(h.tool_hipporag("audit")["rows"])
        self.assertTrue(h.tool_hipporag("verify")["ok"])
        self.assertIn("usage", h.tool_hipporag("demo"))

    def test_tool_never_raises(self):
        self.assertFalse(h.tool_hipporag("nonsense")["ok"])
        self.assertFalse(h.tool_hipporag("retrieve")["ok"])
        self.assertFalse(h.tool_hipporag("index", text="")["ok"])
        self.assertFalse(h.tool_hipporag("delete", passage_id="missing")["ok"])

    # ---------- command route ----------
    def test_handle_command(self):
        r = h.handle_hipporag_command("hipporag index Hassan likes memory --source=notes")
        self.assertEqual(r["added"], 1)
        self.assertTrue(h.handle_hipporag_command("hipporag stats")["ok"])
        self.assertTrue(h.handle_hipporag_command("hippo retrieve Hassan")["ok"])
        self.assertTrue(h.handle_hipporag_command("hipporag qa Hassan")["ok"])
        self.assertTrue(h.handle_hipporag_command("hipporag graph")["ok"])

    def test_handle_command_ignores_others(self):
        self.assertIsNone(h.handle_hipporag_command("hello there"))

    def test_all_exports_resolve(self):
        for name in h.__all__:
            self.assertTrue(hasattr(h, name), name)


if __name__ == "__main__":
    unittest.main()
