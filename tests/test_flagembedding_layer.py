"""FlagEmbedding / BGE layer tests — MIT native port (repo #39).

Covers dense BGE encoding with query instructions, BGE-M3 dense+sparse+
multi-vector hybrid scoring, the cross-encoder-proxy reranker, hard-negative
mining, retrieval evaluation, redacted audit and the tool/command surface.
"""
import json
import math
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

_TMP = tempfile.mkdtemp(prefix="oktimas_bge_")
os.environ["OKTIMAS_FLAGEMBEDDING_AUDIT"] = str(Path(_TMP) / "audit.jsonl")

from brain import flagembedding_layer as B

CORPUS = [
    {"id": "d1", "text": "FAISS builds inverted file and HNSW vector indexes"},
    {"id": "d2", "text": "LanceDB stores columnar tables with versions"},
    {"id": "d3", "text": "GraphRAG extracts entities and community reports"},
    {"id": "d4", "text": "LLMLingua compresses long prompts with token budgets"},
    {"id": "d5", "text": "GPTCache caches exact and semantic query responses"},
]


class BGETestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        env = patch.dict(os.environ, {
            "OKTIMAS_FLAGEMBEDDING_AUDIT": str(Path(self.tmp.name)
                                              / "audit.jsonl"),
        })
        env.start()
        self.addCleanup(env.stop)

    def embedder(self, **kw):
        kw.setdefault("dim", 48)
        return B.BGEEmbedder("bge-small-en-v1.5", **kw)


class MathTests(BGETestCase):
    def test_tokenize(self):
        self.assertEqual(B.tokenize("Agent_Vector 2!"), ["agent", "vector", "2"])
        self.assertEqual(B.tokenize(""), [])

    def test_normalize_safe(self):
        self.assertEqual(B.normalize([0.0, 0.0]), [0.0, 0.0])
        self.assertAlmostEqual(math.sqrt(sum(v * v for v in
                                            B.normalize([3, 4]))), 1.0)

    def test_dot(self):
        self.assertEqual(B.dot([1, 2], [3, 4]), 11.0)

    def test_sigmoid_bounds(self):
        self.assertGreater(B.sigmoid(10), 0.99)
        self.assertLess(B.sigmoid(-10), 0.01)
        self.assertAlmostEqual(B.sigmoid(0.0), 0.5)
        self.assertLess(B.sigmoid(-50), 0.01)

    def test_hash_embed_shape_and_norm(self):
        vec = B.hash_embed("agent memory", 24)
        self.assertEqual(len(vec), 24)
        self.assertAlmostEqual(sum(v * v for v in vec), 1.0, places=9)

    def test_hash_embed_deterministic(self):
        self.assertEqual(B.hash_embed("agent memory", 24),
                         B.hash_embed("agent memory", 24))

    def test_hash_embed_empty(self):
        self.assertEqual(B.hash_embed("", 8), [0.0] * 8)

    def test_hash_embed_large_dim(self):
        vec = B.hash_embed("agent memory", 384)
        self.assertEqual(len(vec), 384)
        self.assertAlmostEqual(sum(v * v for v in vec), 1.0, places=9)

    def test_hash_embed_truncation(self):
        long_text = " ".join(f"w{i}" for i in range(50))
        self.assertEqual(B.hash_embed(long_text, 8, max_length=3),
                         B.hash_embed("w0 w1 w2", 8, max_length=3))

    def test_sparse_weights(self):
        weights = B.sparse_weights("alpha alpha beta")
        self.assertEqual(max(weights.values()), 1.0)
        self.assertGreater(weights["alpha"], weights["beta"])

    def test_sparse_weights_empty(self):
        self.assertEqual(B.sparse_weights(""), {})

    def test_sparse_dot_and_similarity(self):
        a = B.sparse_weights("alpha beta")
        self.assertGreater(B.sparse_dot(a, a), 0.0)
        self.assertAlmostEqual(B.sparse_similarity(a, a), 1.0, places=9)
        self.assertEqual(B.sparse_similarity(a, B.sparse_weights("gamma")), 0.0)

    def test_sparse_similarity_empty(self):
        self.assertEqual(B.sparse_similarity({}, {"a": 1.0}), 0.0)


class EmbedderTests(BGETestCase):
    def test_dim_from_card(self):
        emb = B.BGEEmbedder("bge-base-en-v1.5")
        self.assertEqual(emb.dim, 768)

    def test_unknown_model_falls_back(self):
        emb = B.BGEEmbedder("custom-model", dim=32)
        self.assertEqual(emb.dim, 32)
        self.assertEqual(emb.query_instruction, "")

    def test_dim_clamped(self):
        with self.assertRaises(ValueError):
            B.BGEEmbedder("x", dim=2)

    def test_encode_single_and_list(self):
        emb = self.embedder()
        self.assertEqual(len(emb.encode("agent")), 1)
        self.assertEqual(len(emb.encode(["a", "b"])), 2)
        self.assertEqual(emb.encode([]), [])

    def test_vectors_normalized(self):
        emb = self.embedder()
        vec = emb.encode_corpus(["agent memory"])[0]
        self.assertAlmostEqual(sum(v * v for v in vec), 1.0, places=9)

    def test_normalize_disabled(self):
        emb = self.embedder(normalize_embeddings=False)
        vec = emb.encode_corpus(["agent memory"])[0]
        self.assertNotAlmostEqual(sum(v * v for v in vec), 1.0, places=6)

    def test_query_instruction_changes_query_only(self):
        with_instr = self.embedder()
        plain = self.embedder(query_instruction="")
        self.assertNotEqual(with_instr.encode_queries(["vector"])[0],
                            plain.encode_queries(["vector"])[0])
        self.assertEqual(with_instr.encode_corpus(["vector"])[0],
                         plain.encode_corpus(["vector"])[0])

    def test_max_length_truncation(self):
        emb = self.embedder(max_length=3)
        self.assertEqual(emb.encode_corpus(["a b c d e"])[0],
                         emb.encode_corpus(["a b c"])[0])

    def test_similarity_symmetric(self):
        emb = self.embedder()
        self.assertAlmostEqual(emb.similarity("agent", "memory"),
                               emb.similarity("memory", "agent"))

    def test_similarity_matrix_shape(self):
        emb = self.embedder()
        matrix = emb.similarity_matrix(["a", "b"], ["c", "d", "e"])
        self.assertEqual(len(matrix), 2)
        self.assertEqual(len(matrix[0]), 3)

    def test_semantic_search_ordering(self):
        emb = self.embedder()
        hits = emb.semantic_search("vector indexes", CORPUS, 2)
        self.assertEqual(hits[0]["id"], "d1")
        self.assertEqual([h["score"] for h in hits],
                         sorted([h["score"] for h in hits], reverse=True))

    def test_semantic_search_custom_ids(self):
        emb = self.embedder()
        hits = emb.semantic_search("vectors", ["vector a", "cache b"], 1,
                                   ids=["x", "y"])
        self.assertEqual(hits[0]["id"], "x")

    def test_semantic_search_id_mismatch(self):
        with self.assertRaises(ValueError):
            self.embedder().semantic_search("a", ["b"], 1, ids=["x", "y"])

    def test_semantic_search_accepts_dicts(self):
        emb = self.embedder()
        hits = emb.semantic_search("columnar", CORPUS, 1)
        self.assertEqual(hits[0]["id"], "d2")

    def test_encoded_counter(self):
        emb = self.embedder()
        emb.encode_corpus(["a", "b"])
        self.assertEqual(emb.encoded, 2)

    def test_stats(self):
        stats = self.embedder().stats()
        self.assertEqual(stats["kind"], "dense")
        self.assertTrue(stats["instruction"])
        self.assertEqual(stats["dim"], 48)


class M3Tests(BGETestCase):
    def m3(self):
        return B.BGEM3Embedder("bge-m3", dim=48, colbert_dim=12)

    def test_encode_multi_keys(self):
        enc = self.m3().encode_multi("vector indexes")
        self.assertEqual(set(enc), {"dense", "sparse", "colbert"})
        self.assertEqual(len(enc["dense"]), 48)
        self.assertEqual(len(enc["colbert"]), 2)

    def test_hybrid_score_components(self):
        out = self.m3().hybrid_score("vector indexes", "vector indexes")
        for key in ("dense", "sparse", "colbert", "score", "weights"):
            self.assertIn(key, out)
        self.assertGreater(out["dense"], 0.9)

    def test_hybrid_ordering(self):
        m3 = self.m3()
        self.assertGreater(m3.hybrid_score("vector indexes",
                                           "FAISS vector indexes")["score"],
                           m3.hybrid_score("vector indexes",
                                           "cooking recipes")["score"])

    def test_weights_length_validated(self):
        with self.assertRaises(ValueError):
            self.m3().hybrid_score("a", "b", weights=[1.0, 0.0])

    def test_custom_weights_used(self):
        m3 = self.m3()
        sparse_only = m3.hybrid_score("alpha beta", "alpha beta",
                                      weights=[0.0, 1.0, 0.0])
        self.assertAlmostEqual(sparse_only["score"],
                               sparse_only["sparse"], places=6)

    def test_search_multi(self):
        hits = self.m3().search_multi("columnar versions", CORPUS, 2)
        self.assertEqual(hits[0]["id"], "d2")
        self.assertIn("modes", hits[0])

    def test_search_multi_plain_strings(self):
        hits = self.m3().search_multi("alpha", ["alpha beta", "gamma"], 1)
        self.assertEqual(hits[0]["id"], "0")

    def test_stats_modes(self):
        stats = self.m3().stats()
        self.assertEqual(stats["kind"], "multi")
        self.assertEqual(stats["colbert_dim"], 12)
        self.assertIn("dense", stats["modes"])


class RerankerTests(BGETestCase):
    def test_features_shape(self):
        feats = B.FlagReranker().features("alpha beta", "alpha beta gamma")
        for key in ("coverage", "bigram", "proximity", "length", "raw"):
            self.assertIn(key, feats)

    def test_perfect_match_features(self):
        feats = B.FlagReranker().features("alpha beta", "alpha beta")
        self.assertEqual(feats["coverage"], 1.0)
        self.assertEqual(feats["bigram"], 1.0)

    def test_score_range(self):
        score = B.FlagReranker().score("alpha", "alpha beta")
        self.assertTrue(0.0 <= score <= 1.0)

    def test_unrelated_scores_lower(self):
        reranker = B.FlagReranker()
        self.assertGreater(reranker.score("vector indexes",
                                          "vector indexes for search"),
                           reranker.score("vector indexes",
                                          "cooking recipes dinner"))

    def test_compute_score_batch(self):
        scores = B.FlagReranker().compute_score([("a", "a"), ("a", "b")])
        self.assertEqual(len(scores), 2)
        self.assertGreater(scores[0], scores[1])

    def test_compute_score_unnormalized(self):
        reranker = B.FlagReranker()
        raw = reranker.compute_score([("alpha", "alpha beta")],
                                    normalize=False)[0]
        self.assertGreater(raw, 0.0)
        self.assertFalse(reranker.normalize_scores)

    def test_rerank_ordering_and_ids(self):
        rows = B.FlagReranker().rerank("token budgets", CORPUS, 1)
        self.assertEqual(rows[0]["id"], "d4")
        self.assertIn("features", rows[0])

    def test_rerank_plain_strings(self):
        rows = B.FlagReranker().rerank("alpha", ["alpha beta", "gamma"], 2)
        self.assertEqual(rows[0]["id"], "0")

    def test_rerank_k_clamped(self):
        self.assertEqual(len(B.FlagReranker().rerank("a", ["a", "b"], 99)), 2)

    def test_empty_query_low_score(self):
        self.assertLess(B.FlagReranker().score("", "anything here"), 0.15)

    def test_stats(self):
        reranker = B.FlagReranker()
        reranker.score("a", "a")
        self.assertEqual(reranker.stats()["scored"], 1)


class HardNegativeTests(BGETestCase):
    def test_excludes_positives(self):
        mined = B.mine_hard_negatives(self.embedder(), ["vector indexes"],
                                      CORPUS,
                                      positives={"vector indexes": ["d1"]},
                                      top_n=3)
        self.assertNotIn("d1", [n["id"] for n in mined[0]["negatives"]])

    def test_top_n_limit(self):
        mined = B.mine_hard_negatives(self.embedder(), ["vector"], CORPUS,
                                      top_n=2)
        self.assertLessEqual(len(mined[0]["negatives"]), 2)

    def test_no_positives_returns_all_candidates(self):
        mined = B.mine_hard_negatives(self.embedder(), ["vector"], CORPUS,
                                      top_n=5, search_k=3)
        self.assertLessEqual(len(mined[0]["negatives"]), 3)
        self.assertEqual(mined[0]["positives"], [])

    def test_margin_filters_close_negatives(self):
        loose = B.mine_hard_negatives(self.embedder(), ["vector indexes"],
                                      CORPUS,
                                      positives={"vector indexes": ["d1"]},
                                      top_n=5, margin=0.0)
        tight = B.mine_hard_negatives(self.embedder(), ["vector indexes"],
                                      CORPUS,
                                      positives={"vector indexes": ["d1"]},
                                      top_n=5, margin=1.0)
        self.assertGreaterEqual(len(loose[0]["negatives"]),
                                len(tight[0]["negatives"]))

    def test_best_positive_score_present(self):
        mined = B.mine_hard_negatives(self.embedder(), ["vector indexes"],
                                      CORPUS,
                                      positives={"vector indexes": ["d1"]})
        self.assertIn("best_positive_score", mined[0])


class EvaluateTests(BGETestCase):
    def test_perfect_recall(self):
        out = B.evaluate_retrieval(self.embedder(), ["community reports"],
                                   CORPUS,
                                   {"community reports": ["d3"]}, k=1)
        self.assertEqual(out["recall"], 1.0)
        self.assertEqual(out["mrr"], 1.0)
        self.assertEqual(out["ndcg"], 1.0)

    def test_empty_qrels(self):
        out = B.evaluate_retrieval(self.embedder(), ["x"], CORPUS, {}, k=3)
        self.assertEqual(out["queries"], 0)
        self.assertEqual(out["recall"], 0.0)

    def test_partial_mrr(self):
        emb = self.embedder()
        top2 = emb.semantic_search("vector indexes", CORPUS, 2)
        qrels = {"vector indexes": [top2[1]["id"]]}
        out = B.evaluate_retrieval(emb, list(qrels), CORPUS, qrels, k=2)
        self.assertAlmostEqual(out["mrr"], 0.5)

    def test_missing_doc_scores_zero(self):
        out = B.evaluate_retrieval(self.embedder(), ["vector indexes"],
                                   CORPUS,
                                   {"vector indexes": ["nope"]}, k=1)
        self.assertEqual(out["recall"], 0.0)


class ModelCardTests(BGETestCase):
    def test_required_cards(self):
        for name in ("bge-small-en-v1.5", "bge-base-en-v1.5",
                     "bge-large-en-v1.5", "bge-m3", "bge-reranker-base"):
            self.assertIn(name, B.MODEL_CARDS)

    def test_m3_declares_three_modes(self):
        self.assertEqual(B.MODEL_CARDS["bge-m3"]["modes"],
                         ["dense", "sparse", "colbert"])

    def test_default_weights(self):
        self.assertEqual(B.DEFAULT_WEIGHTS, (0.4, 0.2, 0.4))


class AuditTests(BGETestCase):
    def test_chain_intact(self):
        self.embedder().semantic_search("vector", CORPUS, 2)
        out = B.verify_audit()
        self.assertTrue(out["ok"])
        self.assertGreater(out["entries"], 0)

    def test_no_raw_text_logged(self):
        self.embedder().semantic_search("TOP-SECRET-QUERY", CORPUS, 1)
        body = B.audit_path().read_text(encoding="utf-8")
        self.assertNotIn("TOP-SECRET-QUERY", body)

    def test_tamper_detected(self):
        self.embedder().semantic_search("vector", CORPUS, 1)
        path = B.audit_path()
        lines = path.read_text(encoding="utf-8").splitlines()
        lines[0] = lines[0].replace("semantic_search", "hax")
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        self.assertFalse(B.verify_audit()["ok"])


class ToolBridgeTests(BGETestCase):
    def test_check_and_models(self):
        self.assertIn("BGE", B.tool_bge("check"))
        self.assertIn("bge-m3", B.tool_bge("models"))

    def test_encode_dense(self):
        out = B.tool_bge("encode", text="agent memory", dim=32)
        self.assertIn('"dim": 32', out)

    def test_encode_m3(self):
        out = B.tool_bge("encode", model="bge-m3", dim=48, text="agent memory")
        self.assertIn("colbert_tokens", out)

    def test_search(self):
        out = B.tool_bge("search", query="vector indexes",
                         corpus="vector indexes here || cooking recipes",
                         dim=48, k=1)
        self.assertIn('"id": "0"', out)

    def test_search_requires_corpus(self):
        self.assertIn("❌", B.tool_bge("search", query="x"))

    def test_score(self):
        self.assertIn("similarity", B.tool_bge("score", query="a",
                                               passage="a b"))

    def test_rerank(self):
        out = B.tool_bge("rerank", query="token budgets",
                         doc="token budgets || cooking")
        self.assertIn('"score"', out)

    def test_rerank_requires_docs(self):
        self.assertIn("❌", B.tool_bge("rerank", query="x"))

    def test_m3_op(self):
        out = B.tool_bge("m3", query="vector", passage="vector indexes")
        self.assertIn('"colbert"', out)

    def test_mine_op(self):
        out = B.tool_bge("mine", query="vector",
                         corpus="vector a || cache b", dim=32, k=1)
        self.assertIn("negatives", out)

    def test_demo_and_bench(self):
        demo = json.loads(B.tool_bge("demo")[2:])
        self.assertTrue(demo["ok"], demo["checks"])
        bench = json.loads(B.tool_bge("bench")[2:])
        for key in ("encode_ms", "search_ms", "rerank_ms", "m3_search_ms"):
            self.assertIn(key, bench)

    def test_audit_and_verify(self):
        B.tool_bge("search", query="vector", corpus="vector a", dim=32)
        self.assertIn("semantic_search", B.tool_bge("audit"))
        self.assertIn('"ok": true', B.tool_bge("verify"))

    def test_errors_never_raise(self):
        self.assertIn("❌", B.tool_bge("nope"))
        self.assertIn("❌", B.tool_bge("search", query="x", corpus="y",
                                      dim=1))

    def test_info(self):
        info = B.bge_get_info()
        self.assertEqual(info["license"], "MIT")
        self.assertIn("bge_m3", info["features"])


class CommandRouterTests(BGETestCase):
    def test_non_command(self):
        self.assertIsNone(B.handle_bge_command("colbert search x"))
        self.assertIsNone(B.handle_bge_command(""))

    def test_bare_and_check(self):
        self.assertIn("BGE", B.handle_bge_command("bge"))
        self.assertIn("BGE", B.handle_bge_command("flagembedding check"))

    def test_encode_and_score(self):
        self.assertIn("dim", B.handle_bge_command("bge encode agent memory"))
        self.assertIn("similarity",
                      B.handle_bge_command("bge score agent|agent memory"))

    def test_search_with_k(self):
        out = B.handle_bge_command("bge search vector indexes|"
                                   "vector indexes here || cooking 1")
        self.assertIn('"id"', out)

    def test_rerank_and_m3_and_mine(self):
        self.assertIn("score", B.handle_bge_command("bge rerank token|"
                                                    "token budgets || cooking"))
        self.assertIn("score", B.handle_bge_command("bge m3 vector|vector a"))
        self.assertIn("negatives",
                      B.handle_bge_command("bge mine vector|vector a || cache"))

    def test_misc_and_bad(self):
        for cmd in ("bge models", "bge demo", "bge bench", "bge verify"):
            self.assertTrue(B.handle_bge_command(cmd))
        self.assertIn("❌", B.handle_bge_command("bge nope"))


class DemoBenchUnitTests(BGETestCase):
    def test_demo_all_checks_pass(self):
        out = B.demo()
        self.assertTrue(out["ok"], [c for c in out["checks"] if not c["ok"]])
        self.assertEqual(out["passed"], out["total"])

    def test_bench_measurements(self):
        out = B.bench(n=40, dim=32)
        for key in ("encode_ms", "search_ms", "rerank_ms", "m3_search_ms"):
            self.assertIn(key, out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
