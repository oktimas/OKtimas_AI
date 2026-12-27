"""Batch-2 tests — 16 remaining repos, stdlib native ports over repo_kit."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import repo_batch2 as R
from brain import repo_kit as K

REPOS = list(R.REPOS)


class Batch2Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        env = {}
        for r in REPOS:
            env["OKTIMAS_%s_STATE" % r.upper()] = str(Path(self.tmp.name) / (r + ".json"))
        p = patch.dict(os.environ, env)
        p.start()
        self.addCleanup(p.stop)

    def test_repos_registered(self):
        self.assertEqual(len(REPOS), 16)
        self.assertIn("lancedb", REPOS)
        self.assertIn("prompt_guide", REPOS)

    def test_all_bridges_never_raise(self):
        for r in REPOS:
            with self.subTest(repo=r):
                out = R.tool_batch2("check", r)
                self.assertIsInstance(out, str)
                self.assertTrue(out)

    def test_all_stats(self):
        for r in REPOS:
            with self.subTest(repo=r):
                out = R.tool_batch2("stats", r)
                self.assertIn('"repo"', out)

    def test_lancedb(self):
        R.tool_batch2("add", "lancedb", text="Alpha doc|Beta doc", name="t")
        rows = json.loads(R.tool_batch2("search", "lancedb", text="Alpha", name="t"))
        self.assertTrue(rows)
        self.assertIn("score", rows[0])

    def test_pinecone(self):
        R.tool_batch2("add", "pinecone", text="User likes dark mode", name="ns")
        rows = json.loads(R.tool_batch2("query", "pinecone", text="dark mode", name="ns"))
        self.assertTrue(rows)
        self.assertIn("metadata", rows[0])

    def test_graphrag(self):
        self.assertIn('"ok": true', R.tool_batch2(
            "add", "graphrag", text="Marie Curie born in Warsaw"))
        r = json.loads(R.tool_batch2("query", "graphrag", text="Marie Curie"))
        self.assertTrue(r["hits"])

    def test_neo4j(self):
        R.tool_batch2("add", "neo4j", text="Alice", name="Person")
        rows = json.loads(R.tool_batch2("query", "neo4j", text="Alice", name="Person"))
        self.assertEqual(rows[0]["label"], "Person")

    def test_neo4j_graphrag(self):
        R.tool_batch2("add", "neo4j_graphrag", text="Hassan prefers Roman Urdu")
        rows = json.loads(R.tool_batch2("query", "neo4j_graphrag", text="Roman Urdu"))
        self.assertTrue(rows)

    def test_memgraph(self):
        R.tool_batch2("add", "memgraph", text="A B")
        path = json.loads(R.tool_batch2("query", "memgraph", text="A B"))
        self.assertEqual(path["path"], ["A", "B"])
        ranks = json.loads(R.tool_batch2("run", "memgraph"))
        self.assertTrue(ranks)

    def test_sentence_transformers(self):
        r = R.tool_batch2("add", "sentence_transformers", text="embed me")
        self.assertIn("dims", r)
        rows = json.loads(R.tool_batch2("query", "sentence_transformers",
                                        text="embed me", payload="embed me|other"))
        self.assertTrue(rows)

    def test_flagembedding(self):
        r = R.tool_batch2("add", "flagembedding", text="sample", name="query: ")
        self.assertIn("dims", r)
        rows = json.loads(R.tool_batch2("query", "flagembedding", text="sample",
                                        payload="sample|other"))
        self.assertTrue(rows)

    def test_rerankers(self):
        rows = json.loads(R.tool_batch2("query", "rerankers", text="alpha beta",
                                        payload="alpha doc|unrelated doc"))
        self.assertTrue(rows)
        self.assertGreaterEqual(rows[0]["score"], rows[-1]["score"])

    def test_colbert(self):
        R.tool_batch2("add", "colbert", text="alpha doc|beta doc")
        rows = json.loads(R.tool_batch2("query", "colbert", text="alpha"))
        self.assertTrue(rows)

    def test_llmlingua(self):
        out = R.tool_batch2("run", "llmlingua",
                            text="First sentence here. Second follows. Third ends.",
                            name="0.5")
        self.assertIn('"ok": true', out)
        self.assertIn("compressed_chars", out)

    def test_gptcache(self):
        R.tool_batch2("add", "gptcache", text="favorite color|blue")
        hit = json.loads(R.tool_batch2("query", "gptcache", text="favorite color"))
        self.assertTrue(hit["hit"])
        self.assertEqual(hit["response"], "blue")

    def test_redis(self):
        R.tool_batch2("add", "redis", text="value1", name="k1")
        self.assertIn("value1", R.tool_batch2("query", "redis", name="k1"))
        self.assertIn("k1", json.loads(R.tool_batch2("run", "redis")))
        self.assertTrue(R.redis_delete("k1"))
        self.assertIsNone(R.redis_get("k1"))

    def test_locomo(self):
        R.locomo_add([{"role": "user", "content": "I visited Tokyo next month"}], "s1")
        r = R.locomo_ask("Tokyo", "s1", "single")
        self.assertIn("Tokyo", r["answer"])
        m = R.locomo_ask("Tokyo", "s1", "multi")
        self.assertGreaterEqual(len(m["evidence"]), 1)

    def test_rag_techniques(self):
        R.tool_batch2("add", "rag_techniques", text="Quantum computing basics")
        for pattern in R.RAG_PATTERNS:
            with self.subTest(pattern=pattern):
                r = json.loads(R.tool_batch2("query", "rag_techniques",
                                             text="quantum", name=pattern))
                self.assertTrue(r["ok"])
        self.assertIn('"ok": false', R.tool_batch2("query", "rag_techniques",
                                                   text="x", name="bogus"))

    def test_prompt_guide(self):
        for pattern in R.PROMPT_PATTERNS:
            with self.subTest(pattern=pattern):
                r = json.loads(R.tool_batch2("run", "prompt_guide",
                                             text="Explain AI", name=pattern,
                                             payload="example one|example two"))
                self.assertTrue(r["ok"])
                self.assertTrue(r["prompt"])
        self.assertIn('"ok": false', R.tool_batch2("run", "prompt_guide",
                                                   text="x", name="bogus"))

    def test_command_dispatch(self):
        self.assertIsNone(R.handle_batch2_command("other cmd"))
        out = R.handle_batch2_command("repo2 repos")
        self.assertIn("lancedb", out)
        self.assertIn("repo", R.handle_batch2_command("repo2 stats lancedb"))

    def test_unsupported_op(self):
        self.assertIn("❌", R.tool_batch2("bogus", "lancedb"))


if __name__ == "__main__":
    unittest.main()
