"""LlamaIndex Advanced tests — MIT native extension (repo #16).

Gap-check verified: extends existing llama_index_layer with nodes/chunking,
4 index types, BM25/hybrid retrievers, response synthesis, filters, chat.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import llama_index_advanced as A


class LlamaAdvancedTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.state = str(Path(self.tmp.name) / "state.json")
        self.audit = str(Path(self.tmp.name) / "audit.jsonl")
        p = patch.dict(os.environ, {
            "OKTIMAS_LLAMA_ADV_STATE": self.state,
            "OKTIMAS_LLAMA_ADV_AUDIT": self.audit,
            "OKTIMAS_COGNEE_STATE": str(Path(self.tmp.name) / "cog.json"),
            "OKTIMAS_LANGMEM_STATE": str(Path(self.tmp.name) / "lm.json"),
            "OKTIMAS_LC_STATE": str(Path(self.tmp.name) / "lc.json"),
        })
        p.start()
        self.addCleanup(p.stop)

    def test_check_and_stats(self):
        self.assertIn("LLAMAINDEX ADVANCED", A.check_view())
        g = A.stats()
        self.assertEqual(g["license"], "MIT")
        self.assertIn("run-llama/llama_index", g["source"])

    def test_add_document(self):
        r = A.add_document("Marie Curie was born in Warsaw.", "bio",
                           {"lang": "en"})
        self.assertTrue(r["ok"])
        doc = A._load()["documents"][r["id"]]
        self.assertEqual(doc["metadata"], {"lang": "en"})
        self.assertFalse(A.add_document("x")["ok"])
        self.assertFalse(A.add_document("a" * 200001)["ok"])

    def test_import_existing_docs(self):
        from brain import llama_index_layer as old
        old.doc_add("Legacy document about neural networks", "legacy-src")
        r = A.import_existing_docs()
        self.assertTrue(r["ok"])
        self.assertGreaterEqual(r["added"], 1)
        self.assertEqual(A.import_existing_docs()["added"], 0)

    def test_sentence_splitter(self):
        text = ("First sentence here with some detail. Second sentence follows "
                "with more detail. Third one ends the story. Fourth sentence "
                "adds yet another complete thought here. Fifth closes it all.")
        nodes = A.sentence_splitter(text, 100, 10, {"source": "t"}, "d1")
        self.assertGreaterEqual(len(nodes), 2)
        self.assertIn("source", nodes[0]["metadata"])
        self.assertTrue(nodes[0]["id"].startswith("node_d1_"))

    def test_token_splitter(self):
        nodes = A.token_splitter(" ".join("word%d" % i for i in range(60)),
                                 20, 2, {}, "d2")
        self.assertGreaterEqual(len(nodes), 3)
        self.assertIn("tokens", nodes[0])

    def test_build_nodes(self):
        A.add_document("Alpha facts here. Beta facts there. Gamma at end.", "a")
        r = A.build_nodes("sentence", 40, 5)
        self.assertTrue(r["ok"])
        self.assertGreaterEqual(r["created"], 1)

    def test_build_index_types(self):
        A.add_document("Marie Curie was born in Warsaw. She worked in Paris.", "bio")
        A.build_nodes("sentence", 60, 10)
        for typ in ("vector", "keyword", "list", "tree"):
            with self.subTest(typ=typ):
                r = A.build_index("idx_" + typ, typ)
                self.assertTrue(r["ok"])
                self.assertEqual(r["type"], typ)
        self.assertEqual(len(A.stats()["indexes"]), 4)

    def test_build_index_validation(self):
        self.assertFalse(A.build_index("x", "vector")["ok"])
        self.assertFalse(A.build_index("valid", "bogus")["ok"])

    def test_index_filter(self):
        A.add_document("Alpha tech note", "a", {"team": "eng"})
        A.add_document("Beta finance note", "b", {"team": "fin"})
        A.build_nodes("sentence", 100, 0)
        r = A.build_index("eng", "vector", {"team": "eng"})
        self.assertEqual(r["nodes"], 1)

    def test_retrieve_modes(self):
        A.add_document("Neural networks and deep learning models.", "doc")
        A.build_nodes("sentence", 200, 0)
        A.build_index("ix", "vector")
        for mode in ("vector", "bm25", "keyword", "hybrid"):
            with self.subTest(mode=mode):
                rows = A.retrieve("ix", "neural networks", 3, mode)
                self.assertTrue(rows)
        self.assertEqual(A.retrieve("missing", "x"), [])

    def test_synthesize_modes(self):
        rows = [{"id": "n1", "text": "Marie Curie was born in Warsaw."},
                {"id": "n2", "text": "She worked in Paris on radium."}]
        for mode in ("simple", "refine", "compact", "tree_summarize"):
            with self.subTest(mode=mode):
                r = A.synthesize("Where?", rows, mode)
                self.assertTrue(r["ok"])
                self.assertEqual(r["mode"], mode)
                self.assertTrue(r["answer"])
        self.assertFalse(A.synthesize("x", [])["ok"])

    def test_query_engine(self):
        A.add_document("Marie Curie was born in Warsaw and worked in Paris.", "bio")
        A.build_nodes("sentence", 200, 0)
        A.build_index("iq", "vector")
        r = A.query_engine("iq", "Where was Curie born?", 3, "refine")
        self.assertTrue(r["ok"])
        self.assertIn("Warsaw", r["answer"])
        self.assertEqual(r["index"], "iq")

    def test_chat_history(self):
        A.add_document("Hassan prefers Roman Urdu replies.", "user")
        A.build_nodes("sentence", 200, 0)
        A.build_index("chatidx", "vector")
        for q in ("preferences", "language"):
            r = A.chat(q, "chatidx", "sess1")
            self.assertTrue(r["ok"])
        self.assertEqual(A.chat("again", "chatidx", "sess1")["history"], 3)

    def test_tool_bridge_ops(self):
        self.assertIn("LLAMAINDEX ADVANCED", A.tool_llama_adv("check"))
        self.assertIn('"ok": true', A.tool_llama_adv("doc_add", text="Some useful doc text"))
        self.assertIn('"ok": true', A.tool_llama_adv("build_nodes"))
        self.assertIn('"ok": true', A.tool_llama_adv("build", text="tidx vector"))
        self.assertIn("answer", A.tool_llama_adv("query", index="tidx", text="useful"))
        self.assertIn("indexes", A.tool_llama_adv("stats"))
        self.assertTrue(A.tool_llama_adv("bogus").startswith("❌"))

    def test_tool_bridge_never_raises(self):
        for op in ("check", "stats", "import_existing", "doc_add", "chunk",
                   "build_nodes", "build", "indexes", "retrieve", "query",
                   "chat", "audit"):
            with self.subTest(op=op):
                out = A.tool_llama_adv(op, index="missing", text="x")
                self.assertIsInstance(out, str)
                self.assertTrue(out)

    def test_command_dispatch(self):
        self.assertIsNone(A.handle_llama_adv_command("llama doc add hi"))
        self.assertIn("LLAMAINDEX ADVANCED", A.handle_llama_adv_command("llamaadv"))
        self.assertIn('"ok": true', A.handle_llama_adv_command(
            "llamaadv doc_add CLI document about graphs"))
        self.assertIn("version", A.handle_llama_adv_command("llamaadv stats"))

    def test_audit_written(self):
        A.add_document("Audited doc content here")
        rows = A.audit_path().read_text(encoding="utf-8").splitlines()
        self.assertTrue(rows)
        self.assertIn("llama_index_adv", rows[-1])


if __name__ == "__main__":
    unittest.main()
