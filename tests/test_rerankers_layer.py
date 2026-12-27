"""Rerankers layer tests — MIT native port (repo #40).

Covers text prep, all eight rankers (BM25 math, TF-IDF cosine, overlap,
cross-features, ColBERT MaxSim, RRF, cascade, listwise), score normalization,
pipeline tracing, ranking metrics (hand-computed), JSON store, tool bridge,
command router, audit chain and thread safety.
"""
import json
import math
import os
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import rerankers_layer as R

DOCS = [
    {"id": "d1", "text": "Docker Desktop install karo aur WSL2 backend enable karo."},
    {"id": "d2", "text": "Install Docker on Windows: download the installer, "
                        "enable WSL2, restart, docker run hello-world."},
    {"id": "d3", "text": "Python list reverse karne ke liye slicing use karo."},
    {"id": "d4", "text": "To reverse a string in Python use text[::-1]."},
    {"id": "d5", "text": "Vector database similarity search cosine distance."},
]


class RerankTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        p = patch.dict(os.environ, {
            "OKTIMAS_RERANK_STATE": str(self.root / "state.json"),
            "OKTIMAS_RERANK_AUDIT": str(self.root / "audit.jsonl"),
        })
        p.start()
        self.addCleanup(p.stop)
        self.store = R.RerankStore(path=self.root / "state.json")
        R.reset_store(self.store)


# ------------------------------------------------------------------ text prep
class TextPrepTests(RerankTestCase):
    def test_normalize(self):
        self.assertEqual(R.normalize_text("  Hello   WORLD "), "hello world")

    def test_tokenize_drops_stopwords(self):
        toks = R.tokenize("how do i install docker")
        self.assertIn("install", toks)
        self.assertNotIn("how", toks)

    def test_tokenize_keeps_urdu(self):
        self.assertIn("kaise", R.tokenize("aap kaise ho", stopwords=False))

    def test_as_document_from_text(self):
        doc = R.as_document("plain text", 3)
        self.assertEqual(doc["id"], "d3")
        self.assertEqual(doc["text"], "plain text")

    def test_as_document_from_dict(self):
        doc = R.as_document({"id": "x", "content": "body", "meta": {"a": 1}})
        self.assertEqual((doc["id"], doc["text"], doc["meta"]["a"]),
                         ("x", "body", 1))

    def test_as_documents_dedupes_and_skips_empty(self):
        rows = R.as_documents([{"id": "a", "text": "one"},
                               {"id": "a", "text": "dup"},
                               {"id": "b", "text": "   "},
                               {"id": "c", "text": "three"}])
        self.assertEqual([d["id"] for d in rows], ["a", "c"])

    def test_empty_query_rejected(self):
        with self.assertRaises(ValueError):
            R.BM25Ranker().rank("   ", DOCS)

    def test_huge_query_rejected(self):
        with self.assertRaises(ValueError):
            R.BM25Ranker().rank("a" * (R.MAX_QUERY_CHARS + 1), DOCS)

    def test_top_k_clamped(self):
        self.assertEqual(R._top_k(0), 1)
        self.assertEqual(R._top_k(10 ** 9), R.MAX_TOP_K)


# ---------------------------------------------------------------------- bm25
class BM25Tests(RerankTestCase):
    def test_ranking_relevance(self):
        rows = R.BM25Ranker().rank("install docker windows", DOCS, top_k=3)
        self.assertIn(rows[0]["id"], ("d1", "d2"))

    def test_exact_match_scores_higher(self):
        docs = [{"id": "a", "text": "docker install windows"},
                {"id": "b", "text": "docker"}]
        rows = R.BM25Ranker().rank("docker install windows", docs, top_k=2)
        self.assertEqual(rows[0]["id"], "a")

    def test_scores_non_negative(self):
        rows = R.BM25Ranker().rank("docker", DOCS, top_k=5)
        self.assertTrue(all(r["score"] >= 0 for r in rows))

    def test_empty_docs(self):
        self.assertEqual(R.BM25Ranker().rank("docker", [], top_k=5), [])

    def test_top_k_respected(self):
        rows = R.BM25Ranker().rank("docker install", DOCS, top_k=2)
        self.assertEqual(len(rows), 2)

    def test_ties_break_on_id(self):
        docs = [{"id": "z", "text": "same words"}, {"id": "a", "text": "same words"}]
        rows = R.BM25Ranker().rank("same words", docs, top_k=2)
        self.assertEqual([r["id"] for r in rows], ["a", "z"])

    def test_b_zero_disables_length_normalisation(self):
        long_doc = {"id": "l", "text": "docker " + "filler " * 40}
        short = {"id": "s", "text": "docker"}
        b0 = R.BM25Ranker(b=0.0).scores("docker", [long_doc, short])
        b1 = R.BM25Ranker(b=1.0).scores("docker", [long_doc, short])
        self.assertNotAlmostEqual(b0["l"], b1["l"], places=4)

    def test_stats_shape(self):
        info = R.BM25Ranker(k1=1.2, b=0.5).info()
        self.assertEqual(info["name"], "bm25")
        self.assertEqual(info["k1"], 1.2)


# --------------------------------------------------------------------- tfidf
class TfIdfTests(RerankTestCase):
    def test_identical_document_scores_one(self):
        rows = R.TfIdfRanker().rank("docker install windows",
                                    [{"id": "a", "text": "docker install windows"}])
        self.assertAlmostEqual(rows[0]["score"], 1.0, places=4)

    def test_ranking_sanity(self):
        rows = R.TfIdfRanker().rank("reverse string python", DOCS, top_k=2)
        self.assertIn(rows[0]["id"], ("d3", "d4"))

    def test_empty_docs(self):
        self.assertEqual(R.TfIdfRanker().rank("docker", []), [])

    def test_scores_bounded(self):
        rows = R.TfIdfRanker().rank("docker", DOCS, top_k=5)
        self.assertTrue(all(-1e-9 <= r["score"] <= 1.0 + 1e-9 for r in rows))


# ------------------------------------------------------------------- overlap
class OverlapTests(RerankTestCase):
    def test_full_coverage(self):
        rows = R.OverlapRanker(phrase_bonus=0.0).rank(
            "docker install", [{"id": "a", "text": "docker install"}])
        self.assertAlmostEqual(rows[0]["score"], 1.0, places=5)

    def test_phrase_bonus(self):
        docs = [{"id": "adj", "text": "docker install"},
                {"id": "far", "text": "docker then a lot of filler install"}]
        rows = R.OverlapRanker(phrase_bonus=0.15).rank("docker install", docs)
        self.assertEqual(rows[0]["id"], "adj")

    def test_no_overlap_zero(self):
        rows = R.OverlapRanker().rank("kubernetes", [{"id": "a", "text": "docker"}])
        self.assertEqual(rows[0]["score"], 0.0)

    def test_ranking_sanity(self):
        rows = R.OverlapRanker().rank("install docker windows", DOCS, top_k=2)
        self.assertIn(rows[0]["id"], ("d1", "d2"))


# --------------------------------------------------------------------- cross
class CrossFeatureTests(RerankTestCase):
    def test_feature_keys_and_ranges(self):
        feats = R.CrossFeatureRanker().features("alpha beta", "alpha x beta")
        self.assertEqual(set(feats), {"coverage", "bigram", "proximity",
                                      "density"})
        for value in feats.values():
            self.assertTrue(0.0 <= value <= 1.0)

    def test_proximity_prefers_adjacent(self):
        near = R.CrossFeatureRanker().features("alpha beta", "alpha beta")
        far = R.CrossFeatureRanker().features("alpha beta",
                                             "alpha filler filler filler beta")
        self.assertGreater(near["proximity"], far["proximity"])

    def test_coverage_fraction(self):
        feats = R.CrossFeatureRanker().features("alpha beta gamma",
                                                "alpha beta")
        self.assertAlmostEqual(feats["coverage"], 2.0 / 3.0, places=5)

    def test_ranking_sanity(self):
        rows = R.CrossFeatureRanker().rank("reverse a string in python",
                                          DOCS, top_k=2)
        self.assertIn(rows[0]["id"], ("d3", "d4"))

    def test_weights_override(self):
        ranker = R.CrossFeatureRanker(w_coverage=1.0, w_bigram=0.0,
                                      w_proximity=0.0, w_density=0.0)
        rows = ranker.rank("alpha beta", [{"id": "a", "text": "alpha"}])
        self.assertAlmostEqual(rows[0]["score"], 0.5, places=5)


# ------------------------------------------------------------------- colbert
class ColBERTTests(RerankTestCase):
    def test_token_vector_deterministic_and_normalised(self):
        a = R.token_vector("docker")
        b = R.token_vector("docker")
        self.assertEqual(a, b)
        self.assertEqual(len(a), R._TOKEN_DIM)
        self.assertAlmostEqual(math.sqrt(sum(v * v for v in a)), 1.0, places=5)

    def test_token_vector_custom_dim(self):
        self.assertEqual(len(R.token_vector("x", 32)), 32)

    def test_maxsim_identical_is_one(self):
        score = R.ColBERTRanker().maxsim("docker install", "docker install")
        self.assertAlmostEqual(score, 1.0, places=5)

    def test_related_beats_unrelated(self):
        ranker = R.ColBERTRanker()
        self.assertGreater(ranker.maxsim("docker install", "docker install guide"),
                           ranker.maxsim("docker install", "capital of france"))

    def test_ranking_sanity(self):
        rows = R.ColBERTRanker().rank("docker install windows", DOCS, top_k=2)
        self.assertIn(rows[0]["id"], ("d1", "d2"))

    def test_empty_docs(self):
        self.assertEqual(R.ColBERTRanker().rank("docker", []), [])


# ----------------------------------------------------------------------- rrf
class RRFTests(RerankTestCase):
    def test_simple_fusion(self):
        rows = R.RRFRanker(k=10).fuse([["a", "b"], ["b", "a"]], [1, 1], top_k=2)
        self.assertEqual([r["id"] for r in rows], ["a", "b"])

    def test_weights_dominate(self):
        rows = R.RRFRanker(k=10).fuse([["a", "b"], ["b", "a"]], [10, 1],
                                      top_k=2)
        self.assertEqual(rows[0]["id"], "a")

    def test_accepts_dict_rows(self):
        rows = R.RRFRanker().fuse([[{"id": "a", "score": 9.0}], ["a"]], top_k=1)
        self.assertEqual(rows[0]["id"], "a")

    def test_weight_length_mismatch(self):
        with self.assertRaises(ValueError):
            R.RRFRanker().fuse([["a"], ["b"]], [1.0])

    def test_rank_facade(self):
        rows = R.RRFRanker().rank("install docker windows", DOCS, top_k=3)
        self.assertEqual(len(rows), 3)


# ------------------------------------------------------------------- cascade
class CascadeTests(RerankTestCase):
    def test_cascade_limits_output(self):
        ranker = R.CascadeRanker(stages=[(R.OverlapRanker(), 3),
                                         (R.CrossFeatureRanker(), 2)])
        rows = ranker.rank("install docker windows", DOCS, top_k=10)
        self.assertEqual(len(rows), 2)

    def test_cascade_matches_final_stage_order(self):
        docs = DOCS[:3]
        cascade = R.CascadeRanker(stages=[(R.OverlapRanker(), 10),
                                          (R.CrossFeatureRanker(), 10)])
        rows = cascade.rank("reverse string python", docs, top_k=3)
        direct = R.CrossFeatureRanker().rank("reverse string python", docs,
                                             top_k=3)
        self.assertEqual([r["id"] for r in rows], [r["id"] for r in direct])

    def test_empty_docs(self):
        self.assertEqual(R.CascadeRanker().rank("docker", []), [])


# ------------------------------------------------------------------ listwise
class ListwiseTests(RerankTestCase):
    def test_offline_default_is_deterministic(self):
        ranker = R.ListwiseRanker(window=2, stride=1)
        first = ranker.rank("docker install windows", DOCS, top_k=3)
        second = R.ListwiseRanker(window=2, stride=1).rank(
            "docker install windows", DOCS, top_k=3)
        self.assertEqual([r["id"] for r in first], [r["id"] for r in second])

    def test_llm_permutation_followed(self):
        docs = [{"id": "a", "text": "alpha"}, {"id": "b", "text": "beta"}]
        ranker = R.ListwiseRanker(llm_fn=lambda _p: "b>a", window=4, stride=2)
        rows = ranker.rank("anything", docs, top_k=2)
        self.assertEqual([r["id"] for r in rows], ["b", "a"])

    def test_llm_failure_falls_back(self):
        def boom(_prompt):
            raise RuntimeError("provider down")
        docs = [{"id": "a", "text": "alpha"}, {"id": "b", "text": "beta"}]
        rows = R.ListwiseRanker(llm_fn=boom, window=4).rank("beta", docs, top_k=2)
        self.assertEqual(rows[0]["id"], "b")

    def test_parse_ignores_unknown_ids(self):
        order = R.ListwiseRanker._parse_permutation("zzz 2 > 1 > 3", ["1", "2"])
        self.assertEqual(order[:2], ["2", "1"])

    def test_prompt_masks_secrets(self):
        ranker = R.ListwiseRanker()
        prompt = ranker._prompt("q", [{"id": "a",
                                       "text": "key sk-abcdefghijklmnop"}])
        self.assertNotIn("sk-abcdefghij", prompt)


# ------------------------------------------------------------------ pipeline
class PipelineTests(RerankTestCase):
    def test_run_traces_stages(self):
        pipe = R.RerankPipeline(stages=[R.OverlapRanker(),
                                        R.CrossFeatureRanker()], top_k=3)
        out = pipe.run("install docker windows", DOCS)
        self.assertEqual(len(out["trace"]), 2)
        self.assertEqual(out["trace"][0]["ranker"], "overlap")
        self.assertLessEqual(len(out["results"]), 3)

    def test_min_score_filters(self):
        pipe = R.RerankPipeline(stages=[R.CrossFeatureRanker()], top_k=5,
                                min_score=0.9)
        out = pipe.run("install docker windows", DOCS)
        self.assertTrue(all(r["score"] >= 0.9 for r in out["results"]))

    def test_minmax_normalisation(self):
        pipe = R.RerankPipeline(stages=[R.BM25Ranker()], top_k=5,
                                normalize="minmax")
        scores = [r["score"] for r in pipe.run("docker install", DOCS)["results"]]
        self.assertAlmostEqual(max(scores), 1.0, places=5)
        self.assertGreaterEqual(min(scores), 0.0)

    def test_softmax_sums_to_one(self):
        scores = R.normalize_scores({"a": 1.0, "b": 2.0, "c": 3.0}, "softmax")
        self.assertAlmostEqual(sum(scores.values()), 1.0, places=6)

    def test_zscore_mean_zero(self):
        scores = R.normalize_scores({"a": 1.0, "b": 3.0}, "zscore")
        self.assertAlmostEqual(scores["a"], -scores["b"], places=6)

    def test_invalid_stage_rejected(self):
        with self.assertRaises(ValueError):
            R.RerankPipeline(stages=["not-a-ranker"])

    def test_invalid_normalisation(self):
        with self.assertRaises(ValueError):
            R.RerankPipeline(stages=[R.BM25Ranker()], normalize="magic")

    def test_empty_pipeline_rejected(self):
        with self.assertRaises(ValueError):
            R.RerankPipeline(stages=[])

    def test_pipeline_info(self):
        info = R.RerankPipeline(stages=[R.BM25Ranker()], top_k=4).info()
        self.assertEqual(info["top_k"], 4)
        self.assertEqual(info["stages"][0]["ranker"], "bm25")


# ------------------------------------------------------------------- metrics
class MetricTests(RerankTestCase):
    def test_dcg_known_value(self):
        value = R.dcg([3, 2])
        self.assertAlmostEqual(value, 7.0 + 3.0 / math.log2(3), places=6)

    def test_ndcg_perfect(self):
        self.assertAlmostEqual(R.ndcg_at_k(["a", "b"], {"a": 3, "b": 2}, 2),
                               1.0, places=6)

    def test_ndcg_swapped(self):
        value = R.ndcg_at_k(["b", "a"], {"a": 3, "b": 2}, 2)
        self.assertLess(value, 1.0)
        self.assertGreater(value, 0.8)

    def test_ndcg_no_relevant(self):
        self.assertEqual(R.ndcg_at_k(["x"], {}, 5), 0.0)

    def test_mrr_position_two(self):
        self.assertAlmostEqual(R.mrr_at_k(["x", "a"], {"a": 1}, 5), 0.5)

    def test_map_hand_computed(self):
        value = R.map_at_k(["a", "b", "c"], {"a": 1, "c": 1}, 3)
        self.assertAlmostEqual(value, (1.0 + 2.0 / 3.0) / 2.0, places=6)

    def test_precision_recall_hit(self):
        ranked, rel = ["a", "b", "c"], {"a": 1, "c": 1}
        self.assertAlmostEqual(R.precision_at_k(ranked, rel, 2), 0.5)
        self.assertAlmostEqual(R.recall_at_k(ranked, rel, 3), 1.0)
        self.assertEqual(R.hit_at_k(ranked, rel, 2), 1.0)

    def test_parse_metric_spec(self):
        self.assertEqual(R._parse_metric("ndcg@20"), ("ndcg", 20))
        self.assertEqual(R._parse_metric("mrr"), ("mrr", 10))

    def test_evaluate_means(self):
        qrels = {"q1": {"a": 1}, "q2": {"b": 1}}
        results = {"q1": ["a"], "q2": ["x", "b"]}
        out = R.evaluate(qrels, results, ["ndcg@5", "mrr@5"])
        self.assertEqual(out["queries"], 2)
        self.assertAlmostEqual(out["metrics"]["mrr@5"], 0.75)
        self.assertAlmostEqual(out["metrics"]["ndcg@5"], 0.5 * (1.0 + 1 / math.log2(3)), places=6)

    def test_evaluate_accepts_tuples(self):
        out = R.evaluate({"q": {"a": 1}}, {"q": [("a", 0.9)]}, ["hit@1"])
        self.assertEqual(out["metrics"]["hit@1"], 1.0)

    def test_evaluate_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            R.evaluate([], {})
        with self.assertRaises(ValueError):
            R.evaluate({"q": [1]}, {})

    def test_evaluate_unknown_metric(self):
        with self.assertRaises(ValueError):
            R.evaluate({"q": {"a": 1}}, {"q": ["a"]}, ["bogus@5"])


# --------------------------------------------------------------------- store
class StoreTests(RerankTestCase):
    def test_create_list_drop(self):
        self.store.create("kb")
        self.assertEqual(self.store.names(), ["kb"])
        self.assertTrue(self.store.drop("kb"))
        self.assertEqual(self.store.names(), [])

    def test_duplicate_create(self):
        self.store.create("kb")
        with self.assertRaises(ValueError):
            self.store.create("kb")

    def test_invalid_name(self):
        with self.assertRaises(ValueError):
            self.store.create("bad/name")

    def test_add_docs_dedupes(self):
        self.store.create("kb")
        self.assertEqual(self.store.add_docs("kb", [{"id": "a", "text": "x"}]), 1)
        self.assertEqual(self.store.add_docs("kb", [{"id": "a", "text": "x"}]), 0)

    def test_unknown_collection(self):
        with self.assertRaises(KeyError):
            self.store.get("nope")

    def test_persistence_roundtrip(self):
        self.store.create("kb", [{"id": "a", "text": "docker install"}])
        self.store.set_qrels("kb", {"q1": {"a": 1}})
        reloaded = R.RerankStore(path=self.root / "state.json")
        self.assertEqual(reloaded.info("kb")["docs"], 1)
        self.assertEqual(reloaded.info("kb")["queries"], 1)

    def test_corrupt_state_survivable(self):
        path = self.root / "broken.json"
        path.write_text("{not json", encoding="utf-8")
        store = R.RerankStore(path=path)
        self.assertEqual(store.names(), [])

    def test_stats_shape(self):
        self.store.create("kb")
        stats = self.store.stats()
        self.assertEqual(stats["version"], R.VERSION)
        self.assertIn("kb", stats["collections"])

    def test_search_collection(self):
        self.store.create("kb", DOCS)
        out = R.search_collection("kb", "install docker windows", top_k=2)
        self.assertEqual(len(out["results"]), 2)
        self.assertIn("text", out["results"][0])


# --------------------------------------------------------------- tool/router
class ToolTests(RerankTestCase):
    def test_check_view(self):
        self.assertIn("RERANKERS LAYER", R.tool_rerank("check"))

    def test_full_flow(self):
        self.assertTrue(R.tool_rerank("create", collection="kb").startswith("✅"))
        self.assertTrue(R.tool_rerank("add", collection="kb",
                                     docs="docker install guide").startswith("✅"))
        out = R.tool_rerank("run", collection="kb", query="docker install",
                            top_k=3)
        self.assertTrue(out.startswith("✅"))
        self.assertEqual(json.loads(out[2:])["docs"], 1)

    def test_run_without_docs(self):
        self.assertTrue(R.tool_rerank("run", query="docker").startswith("❌"))

    def test_stats_is_json(self):
        self.assertIn("collections", json.loads(R.tool_rerank("stats")))

    def test_rankers_listing(self):
        data = json.loads(R.tool_rerank("rankers"))
        self.assertIn("bm25", data)

    def test_unknown_op(self):
        self.assertTrue(R.tool_rerank("nonsense").startswith("❌"))

    def test_fuse_op(self):
        payload = json.dumps({"lists": [["a", "b"], ["b", "a"]]})
        out = R.tool_rerank("fuse", payload=payload, top_k=2)
        self.assertEqual(json.loads(out[2:])[0]["id"], "a")

    def test_eval_op(self):
        payload = json.dumps({"qrels": {"q": {"a": 1}},
                              "results": {"q": ["a"]}})
        out = R.tool_rerank("eval", payload=payload, metrics="ndcg@5")
        self.assertAlmostEqual(json.loads(out[2:])["metrics"]["ndcg@5"], 1.0)

    def test_qrels_op(self):
        self.store.create("kb")
        payload = json.dumps({"q1": {"a": 1}})
        self.assertIn("queries=1", R.tool_rerank("qrels", collection="kb",
                                                payload=payload))

    def test_command_create_add_run(self):
        self.assertTrue(R.handle_rerank_command("rerank create kb").startswith("✅"))
        R.handle_rerank_command("rerank add kb docker install on windows")
        out = R.handle_rerank_command("rerank run kb install docker windows cross")
        self.assertTrue(out.startswith("✅"))

    def test_command_ignores_other_text(self):
        self.assertIsNone(R.handle_rerank_command("hello"))

    def test_get_info_shape(self):
        info = R.rerankers_get_info()
        self.assertTrue(info["available"])
        self.assertIn("bm25", info["rankers"])


# --------------------------------------------------------------- demo/bench
class DemoBenchTests(RerankTestCase):
    def test_demo_measured(self):
        data = R.demo()
        self.assertEqual(data["docs"], len(R._CORPUS))
        self.assertGreater(data["best_ndcg@5"], 0.5)
        self.assertIn("fusion", data)
        for name in ("bm25", "cross", "colbert", "rrf"):
            self.assertIn(name, data["rankers"])

    def test_bench_smoke(self):
        data = R.bench(docs_count=50)
        self.assertEqual(data["docs"], 50)
        self.assertTrue(all(v >= 0 for v in data["rankers"].values()))

    def test_audit_chain(self):
        self.store.create("kb", DOCS)
        R.search_collection("kb", "docker install")
        self.assertTrue(R.verify_audit()["ok"])

    def test_audit_tamper_detected(self):
        self.store.create("kb")
        path = R.audit_path()
        lines = path.read_text(encoding="utf-8").splitlines()
        rec = json.loads(lines[0])
        rec["fields"]["collection"] = "tampered"
        lines[0] = json.dumps(rec)
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        self.assertFalse(R.verify_audit()["ok"])

    def test_documents_never_logged(self):
        self.store.create("kb", DOCS)
        R.search_collection("kb", "docker install")
        text = R.audit_path().read_text(encoding="utf-8")
        self.assertNotIn("Docker Desktop install karo", text)

    def test_thread_safe_search(self):
        self.store.create("kb", DOCS)
        errors = []

        def worker():
            try:
                for _ in range(10):
                    R.search_collection("kb", "docker install windows", top_k=3)
            except Exception as exc:               # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=worker) for _ in range(6)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
