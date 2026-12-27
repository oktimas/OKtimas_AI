"""ColBERT layer tests — MIT native port (repo #41).

Covers tokenization, deterministic token embeddings, late-interaction MaxSim,
PLAID-style centroid pruning, residual codec compression, retrieval evaluation,
JSON persistence, redacted audit and the registry tool / command router.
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

_TMP = tempfile.mkdtemp(prefix="oktimas_colbert_")
os.environ["OKTIMAS_COLBERT_STATE"] = str(Path(_TMP) / "state.json")
os.environ["OKTIMAS_COLBERT_AUDIT"] = str(Path(_TMP) / "audit.jsonl")

from brain import colbert_layer as C

DOCS = [
    ("d1", "FAISS builds inverted file and HNSW vector indexes for search"),
    ("d2", "LanceDB stores columnar tables with versions and scalar indexes"),
    ("d3", "GraphRAG extracts entities and builds community reports"),
    ("d4", "GPTCache caches exact and semantic query responses"),
    ("d5", "LLMLingua compresses long prompts with token budgets"),
]


def build_index(compress=False, **cfg):
    base = dict(dim=24, num_centroids=4, nprobe=4, ncells=4)
    base.update(cfg)
    idx = C.ColBERTIndex(C.ColBERTConfig(**base))
    idx.build([{"id": i, "text": t} for i, t in DOCS], compress=compress)
    return idx


class ColBERTTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        env = patch.dict(os.environ, {
            "OKTIMAS_COLBERT_STATE": str(root / "state.json"),
            "OKTIMAS_COLBERT_AUDIT": str(root / "audit.jsonl"),
        })
        env.start()
        self.addCleanup(env.stop)
        self.root = root


class TokenizerTests(ColBERTTestCase):
    def test_short_words_kept(self):
        self.assertEqual(C.wordpiece_lite("Agent Vector"), ["agent", "vector"])

    def test_long_word_split_with_markers(self):
        toks = C.wordpiece_lite("multilingual", subword=4)
        self.assertEqual(toks[0], "mult")
        self.assertTrue(all(t.startswith("##") for t in toks[1:]))
        self.assertEqual("".join([toks[0]] + [t[2:] for t in toks[1:]]),
                         "multilingual")

    def test_punctuation_removed(self):
        self.assertEqual(C.wordpiece_lite("a, b! c?"), ["a", "b", "c"])

    def test_max_len_truncation(self):
        self.assertEqual(len(C.wordpiece_lite("a b c d e", max_len=3)), 3)

    def test_empty_input(self):
        self.assertEqual(C.wordpiece_lite(""), [])
        self.assertEqual(C.wordpiece_lite(None), [])

    def test_unicode_words(self):
        self.assertEqual(C.wordpiece_lite("اردو ماڈل"), ["اردو", "ماڈل"])

    def test_numbers_kept(self):
        self.assertEqual(C.wordpiece_lite("version 2"), ["version", "2"])


class TokenEncoderTests(ColBERTTestCase):
    def test_vector_is_normalized(self):
        vec = list(C._token_vector("agent", 16))
        self.assertAlmostEqual(math.sqrt(sum(v * v for v in vec)), 1.0, places=9)

    def test_deterministic(self):
        self.assertEqual(C._token_vector("agent", 16),
                         C._token_vector("agent", 16))

    def test_different_tokens_differ(self):
        self.assertNotEqual(C._token_vector("agent", 16),
                            C._token_vector("vector", 16))

    def test_encode_tokens_shape(self):
        vecs = C.encode_tokens(["a", "b"], 8)
        self.assertEqual(len(vecs), 2)
        self.assertEqual(len(vecs[0]), 8)

    def test_encode_tokens_empty(self):
        self.assertEqual(C.encode_tokens([], 8), [])

    def test_large_dim_encoding(self):
        vec = C.encode_tokens(["agent"], 96)[0]
        self.assertEqual(len(vec), 96)
        self.assertAlmostEqual(math.sqrt(sum(v * v for v in vec)), 1.0,
                               places=9)


class MaxSimTests(ColBERTTestCase):
    def test_empty_returns_zero(self):
        self.assertEqual(C.maxsim([], [[1.0]]), 0.0)
        self.assertEqual(C.maxsim([[1.0]], []), 0.0)

    def test_self_similarity_is_max(self):
        enc = C.ColBERT(C.ColBERTConfig(dim=16))
        q = enc.encode_query("vector indexes search")
        d = enc.encode_doc("vector indexes search")
        self.assertGreater(C.maxsim(q, d), 0.9)

    def test_unrelated_is_lower(self):
        enc = C.ColBERT(C.ColBERTConfig(dim=16))
        q = enc.encode_query("vector indexes search")
        near = enc.encode_doc("vector indexes search")
        far = enc.encode_doc("cooking recipes for dinner")
        self.assertGreater(C.maxsim(q, near), C.maxsim(q, far))

    def test_query_length_monotonic_positive(self):
        enc = C.ColBERT(C.ColBERTConfig(dim=16))
        d = enc.encode_doc("agent memory cache")
        short = C.maxsim(enc.encode_query("agent"), d)
        long = C.maxsim(enc.encode_query("agent memory cache"), d)
        self.assertLess(short, long)

    def test_normalized_scores_bounded(self):
        enc = C.ColBERT(C.ColBERTConfig(dim=16))
        score = C.maxsim(enc.encode_query("a b c"), enc.encode_doc("a b c"))
        self.assertLessEqual(score, 3.0001)


class ConfigTests(ColBERTTestCase):
    def test_clamps(self):
        cfg = C.ColBERTConfig(dim=1, nbits=99, doc_maxlen=10_000,
                              num_centroids=0, candidates=-5)
        self.assertGreaterEqual(cfg.dim, 4)
        self.assertEqual(cfg.nbits, 8)
        self.assertLessEqual(cfg.doc_maxlen, C.MAX_TOKENS)
        self.assertEqual(cfg.num_centroids, 1)
        self.assertEqual(cfg.candidates, 0)

    def test_roundtrip(self):
        cfg = C.ColBERTConfig(dim=24, nprobe=3)
        again = C.ColBERTConfig.from_dict(cfg.to_dict())
        self.assertEqual(again.dim, 24)
        self.assertEqual(again.nprobe, 3)

    def test_from_dict_ignores_unknown(self):
        cfg = C.ColBERTConfig.from_dict({"dim": 12, "nope": 1})
        self.assertEqual(cfg.dim, 12)


class EncoderTests(ColBERTTestCase):
    def test_query_maxlen_applied(self):
        enc = C.ColBERT(C.ColBERTConfig(query_maxlen=3))
        self.assertEqual(len(enc.tokenize("a b c d e", True)), 3)

    def test_doc_maxlen_applied(self):
        enc = C.ColBERT(C.ColBERTConfig(doc_maxlen=2))
        self.assertEqual(len(enc.tokenize("a b c d", False)), 2)

    def test_augment_adds_mask_tokens(self):
        enc = C.ColBERT(C.ColBERTConfig(augment=True, query_maxlen=8))
        self.assertIn("[mask]", enc.tokenize("agent", True))
        plain = C.ColBERT(C.ColBERTConfig(augment=False, query_maxlen=8))
        self.assertNotIn("[mask]", plain.tokenize("agent", True))

    def test_encode_shapes(self):
        enc = C.ColBERT(C.ColBERTConfig(dim=12))
        self.assertEqual(len(enc.encode_query("a b")[0]), 12)
        self.assertEqual(len(enc.encode_doc("a b c")), 3)

    def test_score_pair_and_batch(self):
        enc = C.ColBERT(C.ColBERTConfig(dim=12))
        self.assertAlmostEqual(enc.score_pairs([("a", "a")])[0],
                               enc.score("a", "a"))

    def test_rerank_ordering_and_ids(self):
        enc = C.ColBERT(C.ColBERTConfig(dim=16))
        rows = enc.rerank("vector indexes", [{"id": "x", "text": "vector indexes"},
                                            {"id": "y", "text": "cooking"}], 2)
        self.assertEqual(rows[0]["id"], "x")
        self.assertEqual([r["score"] for r in rows],
                         sorted([r["score"] for r in rows], reverse=True))

    def test_rerank_accepts_plain_text(self):
        enc = C.ColBERT(C.ColBERTConfig(dim=12))
        rows = enc.rerank("alpha", ["alpha beta", "gamma"], 1)
        self.assertEqual(rows[0]["id"], "0")

    def test_rerank_k_clamped(self):
        enc = C.ColBERT(C.ColBERTConfig(dim=12))
        self.assertEqual(len(enc.rerank("a", ["a", "b"], 99)), 2)


class ResidualCodecTests(ColBERTTestCase):
    def _trained(self, nbits=2):
        enc = C.ColBERT(C.ColBERTConfig(dim=8))
        vectors = [enc.encode_doc(t) for _, t in DOCS]
        flat = [v for doc in vectors for v in doc]
        centers, _ = C.kmeans(flat, 3, iterations=5, seed=1)
        codec = C.ResidualCodec(nbits).train(flat, centers)
        return codec, flat

    def test_untrained_raises(self):
        with self.assertRaises(ValueError):
            C.ResidualCodec(2).compress([0.0, 1.0])

    def test_roundtrip_error_small(self):
        codec, flat = self._trained()
        for vec in flat[:10]:
            cid, codes = codec.compress(vec)
            back = codec.decompress(cid, codes)
            err = math.sqrt(sum((a - b) ** 2 for a, b in zip(vec, back)))
            self.assertLess(err, 0.5)

    def test_more_bits_reduce_error(self):
        def mean_error(nbits):
            codec, flat = self._trained(nbits=nbits)
            errs = []
            for vec in flat[:10]:
                cid, codes = codec.compress(vec)
                back = codec.decompress(cid, codes)
                errs.append(math.sqrt(sum((a - b) ** 2
                                          for a, b in zip(vec, back))))
            return sum(errs) / len(errs)
        self.assertLess(mean_error(4), mean_error(2))

    def test_bits_reduce_precision(self):
        codec, flat = self._trained(nbits=2)
        cid, codes = codec.compress(flat[0])
        self.assertTrue(all(code < codec.levels for code in codes))

    def test_bytes_per_token(self):
        codec, _ = self._trained(nbits=2)
        self.assertEqual(codec.bytes_per_token(32), 4 + 8)

    def test_stats(self):
        codec, _ = self._trained()
        stats = codec.stats()
        self.assertTrue(stats["trained"])
        self.assertEqual(stats["levels"], 4)

    def test_train_without_vectors(self):
        codec = C.ResidualCodec(2).train([], [[0.0, 0.0]])
        self.assertTrue(codec.trained)
        self.assertEqual(codec.lo, [0.0, 0.0])


class IndexBuildTests(ColBERTTestCase):
    def test_build_stats(self):
        idx = build_index()
        stats = idx.stats()
        self.assertEqual(stats["docs"], 5)
        self.assertGreater(stats["tokens"], 20)
        self.assertGreater(stats["centroids"], 0)

    def test_build_with_explicit_ids_and_meta(self):
        idx = C.ColBERTIndex(C.ColBERTConfig(dim=12, num_centroids=2))
        idx.build([{"text": "alpha beta"}], ids=["x"], metas=[{"src": "t"}])
        self.assertEqual(idx.ids, ["x"])
        self.assertEqual(idx.search("alpha", 1)[0]["meta"], {"src": "t"})

    def test_build_length_mismatch(self):
        idx = C.ColBERTIndex(C.ColBERTConfig(dim=8))
        with self.assertRaises(ValueError):
            idx.build(["a"], ids=["x", "y"])
        with self.assertRaises(ValueError):
            idx.build(["a"], ids=["x"], metas=[{}, {}])

    def test_build_plain_strings(self):
        idx = C.ColBERTIndex(C.ColBERTConfig(dim=8, num_centroids=1))
        idx.build(["alpha beta", "gamma delta"])
        self.assertEqual(len(idx.ids), 2)

    def test_build_empty(self):
        idx = C.ColBERTIndex(C.ColBERTConfig(dim=8))
        stats = idx.build([])
        self.assertEqual(stats["docs"], 0)
        self.assertEqual(idx.search("anything", 3), [])


class IndexSearchTests(ColBERTTestCase):
    def test_exact_search_ranks_match(self):
        idx = build_index()
        hits = idx.search_exact("vector indexes for search", 2)
        self.assertEqual(hits[0]["id"], "d1")

    def test_search_matches_exact_when_probing_all(self):
        idx = build_index(nprobe=8, ncells=8)
        for query in ("vector indexes", "community reports", "prompt budgets"):
            self.assertEqual([r["id"] for r in idx.search(query, 3)],
                             [r["id"] for r in idx.search_exact(query, 3)])

    def test_prune_respects_nprobe_and_ncells(self):
        idx = build_index()
        qvecs = idx.encoder.encode_query("vector indexes")
        scores = idx._centroid_scores(qvecs)
        probe = idx._prune(qvecs, scores, nprobe=1, ncells=1)
        self.assertLessEqual(len(probe), 2)

    def test_search_returns_k_and_sorted(self):
        idx = build_index()
        hits = idx.search("indexes tables reports", 3)
        self.assertLessEqual(len(hits), 3)
        self.assertEqual([h["score"] for h in hits],
                         sorted([h["score"] for h in hits], reverse=True))

    def test_search_k_clamped(self):
        self.assertLessEqual(len(build_index().search("agent", 10_000)), 5)

    def test_search_empty_query(self):
        self.assertEqual(build_index().search("", 3), [])

    def test_search_is_deterministic(self):
        idx = build_index()
        self.assertEqual(idx.search("vector indexes", 2),
                         idx.search("vector indexes", 2))

    def test_search_candidates_limit(self):
        idx = build_index()
        hits = idx.search("vector indexes", 5, candidates=2)
        self.assertLessEqual(len(hits), 2)

    def test_compressed_index_keeps_top_hit(self):
        idx = build_index(compress=True)
        self.assertEqual(idx.search("columnar tables versions", 1)[0]["id"],
                         "d2")

    def test_compressed_stats(self):
        idx = build_index(compress=True)
        stats = idx.stats()
        self.assertTrue(stats["compressed"])
        self.assertGreater(stats["compression"], 1.5)
        self.assertEqual(stats["bytes_stored"] < stats["bytes_exact"], True)

    def test_rerank_uses_exact(self):
        idx = build_index()
        self.assertEqual(idx.rerank("community reports", 1)[0]["id"],
                         idx.search_exact("community reports", 1)[0]["id"])

    def test_unknown_prune_override_safe(self):
        idx = build_index()
        self.assertTrue(idx.search("vector", 2, nprobe=99, ncells=99))


class EvaluateTests(ColBERTTestCase):
    def test_perfect_retrieval(self):
        idx = build_index()
        qrels = {"community reports": ["d3"]}
        out = C.evaluate_retrieval(idx, list(qrels), qrels, k=2)
        self.assertEqual(out["recall"], 1.0)
        self.assertEqual(out["mrr"], 1.0)
        self.assertEqual(out["ndcg"], 1.0)
        self.assertEqual(out["queries"], 1)

    def test_no_qrels_returns_zeros(self):
        out = C.evaluate_retrieval(build_index(), ["x"], {}, k=3)
        self.assertEqual(out["queries"], 0)
        self.assertEqual(out["recall"], 0.0)

    def test_missing_relevant_doc(self):
        idx = build_index()
        qrels = {"community reports": ["nope"]}
        out = C.evaluate_retrieval(idx, list(qrels), qrels, k=1)
        self.assertEqual(out["mrr"], 0.0)
        self.assertEqual(out["recall"], 0.0)

    def test_exact_agreement_range(self):
        idx = build_index()
        out = C.evaluate_retrieval(idx, ["vector indexes"],
                                   {"vector indexes": ["d1"]}, k=3)
        self.assertTrue(0.0 <= out["exact_agreement"] <= 1.0)

    def test_mrr_partial_rank(self):
        idx = build_index()
        top = idx.search_exact("vector indexes", 2)
        qrels = {"vector indexes": [top[1]["id"]]}
        out = C.evaluate_retrieval(idx, list(qrels), qrels, k=2)
        self.assertAlmostEqual(out["mrr"], 0.5)


class PersistenceTests(ColBERTTestCase):
    def test_to_dict_from_dict(self):
        idx = build_index()
        again = C.ColBERTIndex.from_dict(idx.to_dict())
        self.assertEqual(again.search("community reports", 1)[0]["id"],
                         "d3")

    def test_save_load_path(self):
        path = self.root / "idx.json"
        build_index().save(path)
        loaded = C.ColBERTIndex.load(path)
        self.assertEqual(loaded.stats()["docs"], 5)

    def test_load_missing_is_empty(self):
        self.assertEqual(C.ColBERTIndex.load(self.root / "nope.json").ids, [])

    def test_load_corrupt_is_empty(self):
        path = self.root / "bad.json"
        path.write_text("{oops", encoding="utf-8")
        self.assertEqual(C.ColBERTIndex.load(path).ids, [])

    def test_state_path_env(self):
        self.assertEqual(C.state_path(), self.root / "state.json")
        self.assertEqual(C.audit_path(), self.root / "audit.jsonl")


class AuditTests(ColBERTTestCase):
    def test_chain_intact(self):
        build_index().search("vector", 1)
        out = C.verify_audit()
        self.assertTrue(out["ok"])
        self.assertGreater(out["entries"], 0)

    def test_no_raw_text_logged(self):
        idx = C.ColBERTIndex(C.ColBERTConfig(dim=8, num_centroids=1))
        idx.build([{"id": "x", "text": "TOP-SECRET-DOCUMENT-BODY"}])
        idx.search("secret", 1)
        body = C.audit_path().read_text(encoding="utf-8")
        self.assertNotIn("TOP-SECRET-DOCUMENT-BODY", body)
        self.assertIn("build", body)

    def test_tamper_detected(self):
        build_index()
        path = C.audit_path()
        lines = path.read_text(encoding="utf-8").splitlines()
        lines[0] = lines[0].replace("build", "hax")
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        self.assertFalse(C.verify_audit()["ok"])

    def test_missing_audit_file(self):
        self.assertEqual(C.verify_audit()["entries"], 0)


class ToolBridgeTests(ColBERTTestCase):
    def test_check_and_help(self):
        self.assertIn("COLBERT LAYER", C.tool_colbert("check"))
        self.assertIn("COLBERT LAYER", C.tool_colbert("help"))

    def test_stats_empty(self):
        out = C.tool_colbert("stats")
        self.assertIn('"docs": 0', out)

    def test_index_search_flow(self):
        out = C.tool_colbert("index", docs="alpha vector || beta cache")
        self.assertTrue(out.startswith("✅"))
        self.assertIn('"docs": 2', out)
        out = C.tool_colbert("search", query="alpha vector", k=1)
        self.assertIn('"d0"', out)

    def test_index_requires_docs(self):
        self.assertIn("❌", C.tool_colbert("index", docs=""))

    def test_rerank_op(self):
        out = C.tool_colbert("rerank", query="vector indexes",
                             doc="vector indexes || cooking recipes", k=1)
        self.assertIn('"id": "0"', out)

    def test_encode_op(self):
        out = C.tool_colbert("encode", text="agent memory")
        self.assertIn('"tokens": 2', out)

    def test_maxsim_op(self):
        out = C.tool_colbert("maxsim", query="agent", doc="agent")
        self.assertIn("score", out)

    def test_eval_op(self):
        C.tool_colbert("index", docs="vector indexes || cache layer")
        out = C.tool_colbert("eval", query="vector indexes", k=2)
        self.assertIn('"recall"', out)

    def test_demo_and_bench(self):
        demo = json.loads(C.tool_colbert("demo")[2:])
        self.assertTrue(demo["ok"], demo["checks"])
        bench = json.loads(C.tool_colbert("bench")[2:])
        for key in ("build_ms", "search_ms", "exact_ms", "compression"):
            self.assertIn(key, bench)

    def test_stats_audit_verify_reset(self):
        C.tool_colbert("index", docs="alpha || beta")
        self.assertIn('"docs"', C.tool_colbert("stats"))
        self.assertIn("build", C.tool_colbert("audit"))
        self.assertIn('"ok": true', C.tool_colbert("verify"))
        self.assertIn("reset", C.tool_colbert("reset"))
        self.assertIn('"docs": 0', C.tool_colbert("stats"))

    def test_errors_never_raise(self):
        self.assertIn("❌", C.tool_colbert("nope"))
        self.assertIn("❌", C.tool_colbert("search", query="x", k="bad"))

    def test_info(self):
        info = C.colbert_get_info()
        self.assertEqual(info["license"], "MIT")
        self.assertIn("plaid_pruning", info["features"])


class CommandRouterTests(ColBERTTestCase):
    def test_non_command(self):
        self.assertIsNone(C.handle_colbert_command("st_embed encode x"))
        self.assertIsNone(C.handle_colbert_command(""))

    def test_bare_and_check(self):
        self.assertIn("COLBERT LAYER", C.handle_colbert_command("colbert"))
        self.assertIn("COLBERT LAYER",
                      C.handle_colbert_command("colbertv2 check"))

    def test_index_and_search_with_k(self):
        C.handle_colbert_command("colbert index alpha vector || beta cache")
        out = C.handle_colbert_command("colbert search alpha vector 1")
        self.assertIn('"d0"', out)

    def test_rerank_command(self):
        out = C.handle_colbert_command("colbert rerank vector | vector indexes")
        self.assertIn('"score"', out)

    def test_maxsim_and_encode(self):
        self.assertIn("score", C.handle_colbert_command("colbert maxsim a|a"))
        self.assertIn("tokens", C.handle_colbert_command("colbert encode agent"))

    def test_eval_and_misc(self):
        C.handle_colbert_command("colbert index alpha || beta")
        self.assertIn("recall", C.handle_colbert_command("colbert eval alpha"))
        for cmd in ("colbert stats", "colbert demo", "colbert bench",
                    "colbert verify"):
            self.assertTrue(C.handle_colbert_command(cmd))

    def test_bad_command(self):
        self.assertIn("❌", C.handle_colbert_command("colbert nope"))


class DemoBenchUnitTests(ColBERTTestCase):
    def test_demo_checks_all_pass(self):
        out = C.demo()
        self.assertTrue(out["ok"],
                        [c for c in out["checks"] if not c["ok"]])
        self.assertEqual(out["passed"], out["total"])

    def test_bench_measurements(self):
        out = C.bench(n=40, dim=16)
        for key in ("build_ms", "search_ms", "exact_ms",
                    "compress_build_ms", "compressed_search_ms",
                    "compression", "tokens", "centroids"):
            self.assertIn(key, out)
        self.assertGreater(out["compression"], 1.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
