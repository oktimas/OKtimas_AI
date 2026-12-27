"""Tests for brain/sentence_transformers_layer.py (#38 native port)."""
import json
import os
import tempfile
import threading
import unittest
from pathlib import Path

_TMP = tempfile.mkdtemp(prefix="stemb_")
os.environ["OKTIMAS_ST_EMBED_STATE"] = os.path.join(_TMP, "state.json")
os.environ["OKTIMAS_ST_EMBED_AUDIT"] = os.path.join(_TMP, "audit.jsonl")

from brain import sentence_transformers_layer as L  # noqa: E402

CORPUS = [
    "Docker image build fails when the base image is missing",
    "Kubernetes pod crash loop due to readiness probe timeout",
    "Postgres query slow because index is missing on the join column",
    "Python asyncio task cancelled when the event loop closes early",
    "React state not updating because the setter mutates the array",
    "Redis cache eviction caused by maxmemory policy allkeys-lru",
]


class TestTextUtils(unittest.TestCase):
    def test_normalize_casefold_and_spaces(self):
        self.assertEqual(L.normalize_text("  Hello   WORLD "), "hello world")

    def test_normalize_strips_accents(self):
        self.assertEqual(L.normalize_text("Café naïve"), "cafe naive")

    def test_normalize_nfkc(self):
        self.assertEqual(L.normalize_text("ﬁle"), "file")

    def test_normalize_none(self):
        self.assertEqual(L.normalize_text(None), "")

    def test_normalize_truncates(self):
        old = L.MAX_INPUT_CHARS
        L.MAX_INPUT_CHARS = 5
        try:
            self.assertLessEqual(len(L.normalize_text("abcdefgh")), 5)
        finally:
            L.MAX_INPUT_CHARS = old

    def test_tokenize_words(self):
        self.assertEqual(L.tokenize_words("Docker build, fails!"),
                         ["docker", "build", "fails"])

    def test_tokenize_urdu(self):
        self.assertEqual(L.tokenize_words("میرا نام حسن ہے"), ["میرا", "نام", "حسن", "ہے"])

    def test_tokenize_empty(self):
        self.assertEqual(L.tokenize_words(""), [])

    def test_char_ngrams_boundaries(self):
        grams = L.char_ngrams("ab", 3, 3)
        self.assertIn("<ab", grams)
        self.assertIn("ab>", grams)

    def test_char_ngrams_lengths(self):
        self.assertTrue(all(len(g) == 4 for g in L.char_ngrams("abcdef", 4, 4)))

    def test_featurize_prefixes(self):
        kinds = {f.split(":", 1)[0] for f, _ in L.featurize("docker build")}
        self.assertEqual(kinds, {"w", "b", "c"})

    def test_featurize_weights(self):
        feats = dict(L.featurize("docker build", use_bigram=True))
        self.assertAlmostEqual(feats["w:docker"], 1.0)
        self.assertAlmostEqual(feats["b:docker_build"], 0.5)

    def test_featurize_char_disabled(self):
        kinds = {f.split(":", 1)[0] for f, _ in L.featurize("docker", use_char=False)}
        self.assertNotIn("c", kinds)

    def test_featurize_word_disabled(self):
        kinds = {f.split(":", 1)[0]
                 for f, _ in L.featurize("docker", use_word=False, use_bigram=False)}
        self.assertEqual(kinds, {"c"})

    def test_featurize_empty(self):
        self.assertEqual(L.featurize(""), [])


class TestVectors(unittest.TestCase):
    def test_dot(self):
        self.assertAlmostEqual(L.dot([1, 2, 3], [4, 5, 6]), 32.0)

    def test_norm(self):
        self.assertAlmostEqual(L.norm([3, 4]), 5.0)

    def test_cosine_identical(self):
        self.assertAlmostEqual(L.cosine([1, 2], [1, 2]), 1.0)

    def test_cosine_orthogonal(self):
        self.assertAlmostEqual(L.cosine([1, 0], [0, 1]), 0.0)

    def test_cosine_zero_vector(self):
        self.assertEqual(L.cosine([0, 0], [1, 1]), 0.0)

    def test_euclidean(self):
        self.assertAlmostEqual(L.euclidean([0, 0], [3, 4]), 5.0)

    def test_unit_norm(self):
        v = L.unit_norm([3, 4])
        self.assertAlmostEqual(L.norm(v), 1.0)

    def test_unit_norm_zero(self):
        self.assertEqual(L.unit_norm([0, 0]), [0.0, 0.0])

    def test_mean_center_zero_sum(self):
        rows = L.mean_center([[1.0, 0.0], [3.0, 2.0]])
        for i in (0, 1):
            self.assertAlmostEqual(rows[0][i] + rows[1][i], 0.0)

    def test_mean_center_empty(self):
        self.assertEqual(L.mean_center([]), [])

    def test_truncate_dim_and_norm(self):
        v = L.truncate([0.5, 0.5, 0.5, 0.5], 2)
        self.assertEqual(len(v), 2)
        self.assertAlmostEqual(L.norm(v), 1.0)

    def test_truncate_clamps(self):
        self.assertEqual(len(L.truncate([0.1, 0.2], 99)), 2)


class TestPooling(unittest.TestCase):
    def test_mean(self):
        self.assertEqual(L.pool([[1, 3], [3, 5]], "mean"), [2.0, 4.0])

    def test_cls(self):
        self.assertEqual(L.pool([[1, 3], [3, 5]], "cls"), [1, 3])

    def test_max(self):
        self.assertEqual(L.pool([[1, 5], [3, 2]], "max"), [3, 5])

    def test_weighted(self):
        self.assertEqual(L.pool([[0, 0], [2, 4]], "weighted", [1, 3]), [1.5, 3.0])

    def test_weighted_without_weights_falls_back(self):
        self.assertEqual(L.pool([[2, 2], [4, 4]], "weighted"), [3.0, 3.0])

    def test_empty(self):
        self.assertEqual(L.pool([], "mean"), [])


class TestHashingEncoder(unittest.TestCase):
    def setUp(self):
        self.enc = L.HashingEncoder(dim=64, seed=7).fit(CORPUS)

    def test_dim(self):
        self.assertEqual(self.enc.dim, 64)

    def test_deterministic(self):
        self.assertEqual(self.enc.encode("docker build fails"),
                         self.enc.encode("docker build fails"))

    def test_normalized(self):
        self.assertAlmostEqual(L.norm(self.enc.encode("docker build fails")), 1.0)

    def test_different_texts_differ(self):
        self.assertNotEqual(self.enc.encode("docker build"),
                            self.enc.encode("redis eviction"))

    def test_df_filled(self):
        self.assertGreater(len(self.enc.df), 10)
        self.assertEqual(self.enc.n_docs, len(CORPUS))

    def test_idf_changes_vector(self):
        plain = L.HashingEncoder(dim=64, seed=7)
        self.assertNotEqual(plain.encode("docker build fails"),
                            self.enc.encode("docker build fails"))

    def test_sif_rare_word_heavier(self):
        enc = L.HashingEncoder(dim=64, seed=7, sif=True).fit(CORPUS)
        self.assertGreater(enc._sif("w:kubernetes"), enc._sif("w:the"))

    def test_sublinear_tf(self):
        self.assertTrue(all(abs(v) <= 10 for v in self.enc.encode("docker " * 30)))

    def test_char_only_model(self):
        enc = L.HashingEncoder(dim=64, seed=7, use_word=False, use_bigram=False)
        self.assertNotEqual(enc.encode("zzzz"), enc.encode("qqqq"))

    def test_seed_changes_vector(self):
        self.assertNotEqual(L.HashingEncoder(dim=64, seed=7).encode("docker"),
                            L.HashingEncoder(dim=64, seed=9).encode("docker"))

    def test_empty_text_zero(self):
        self.assertEqual(L.norm(self.enc.encode("")), 0.0)

    def test_dim_minimum(self):
        self.assertEqual(L.HashingEncoder(dim=2).dim, 8)

    def test_set_center(self):
        enc = L.HashingEncoder(dim=64, seed=7, center=True)
        before = enc.encode("docker build")
        enc.set_center([enc.encode(d) for d in CORPUS])
        self.assertIsNotNone(enc.mean)
        self.assertNotEqual(before, enc.encode("docker build"))


class TestPooledEncoder(unittest.TestCase):
    def _token_embed(self, token):
        return [float(len(token)), float(sum(ord(c) for c in token) % 7)]

    def test_mean_pooling(self):
        enc = L.PooledEncoder(self._token_embed, "mean")
        self.assertAlmostEqual(L.norm(enc.encode("ab cde")), 1.0)

    def test_cls_pooling(self):
        enc = L.PooledEncoder(self._token_embed, "cls")
        self.assertEqual(len(enc.encode("ab cde")), 2)

    def test_empty_text_still_encodes(self):
        enc = L.PooledEncoder(self._token_embed, "mean")
        self.assertEqual(len(enc.encode("")), 2)

    def test_invalid_embedder(self):
        with self.assertRaises(TypeError):
            L.PooledEncoder("nope")


class TestSentenceTransformer(unittest.TestCase):
    def setUp(self):
        self.model = L.SentenceTransformer(L._DEFAULT_MODEL, corpus=CORPUS)

    def test_repr(self):
        self.assertIn("SentenceTransformer", repr(self.model))

    def test_default_dim(self):
        self.assertEqual(self.model.get_sentence_embedding_dimension(), 384)

    def test_mini_dim(self):
        self.assertEqual(
            L.SentenceTransformer("oktimas-mini-l6-h256")
            .get_sentence_embedding_dimension(), 256)

    def test_encode_str(self):
        vec = self.model.encode("docker build fails")
        self.assertIsInstance(vec, list)
        self.assertEqual(len(vec), 384)

    def test_encode_list(self):
        vecs = self.model.encode(["a", "b c"])
        self.assertEqual(len(vecs), 2)
        self.assertAlmostEqual(L.norm(vecs[0]), 1.0)

    def test_encode_deterministic(self):
        self.assertEqual(self.model.encode("x y"), self.model.encode("x y"))

    def test_encode_unnormalized(self):
        self.assertAlmostEqual(
            L.norm(self.model.encode("docker build", normalize_embeddings=False)),
            1.0, places=6)

    def test_convert_to_list(self):
        self.assertIsInstance(self.model.encode("a", convert_to="list"), list)

    def test_convert_to_tensor_raises(self):
        with self.assertRaises(ValueError):
            self.model.encode("a", convert_to="tensor")

    def test_convert_to_unknown_raises(self):
        with self.assertRaises(ValueError):
            self.model.encode("a", convert_to="csv")

    def test_truncate_dim(self):
        vec = self.model.encode("docker build fails", truncate_dim=32)
        self.assertEqual(len(vec), 32)
        self.assertAlmostEqual(L.norm(vec), 1.0)

    def test_prompt_name_changes_vector(self):
        self.assertNotEqual(self.model.encode("docker build fails"),
                            self.model.encode("docker build fails",
                                              prompt_name="query"))

    def test_prompt_changes_vector(self):
        self.assertNotEqual(self.model.encode("docker"),
                            self.model.encode("docker", prompt="search:"))

    def test_default_prompt_name(self):
        self.model.default_prompt_name = "query"
        self.assertEqual(self.model.encode("docker"),
                         self.model.encode("docker", prompt_name="query"))

    def test_encode_query(self):
        self.assertEqual(self.model.encode_query("docker"),
                         self.model.encode("docker", prompt_name="query"))

    def test_encode_document_empty_prompt(self):
        self.assertEqual(self.model.encode_document("docker"),
                         self.model.encode("docker", prompt_name="passage"))

    def test_max_seq_length(self):
        self.assertEqual(self.model.get_max_seq_length(), 256)

    def test_tokenize(self):
        out = self.model.tokenize("docker build fails")
        self.assertEqual(out["n"], 3)
        self.assertEqual(len(out["ids"]), 3)

    def test_similarity_self(self):
        self.assertAlmostEqual(self.model.similarity("docker build", "docker build"), 1.0)

    def test_similarity_symmetric(self):
        a, b = "docker build fails", "redis eviction policy"
        self.assertAlmostEqual(self.model.similarity(a, b),
                               self.model.similarity(b, a))

    def test_similarity_pairwise(self):
        scores = self.model.similarity_pairwise(["a", "b"], ["a", "zzz"])
        self.assertGreater(scores[0], scores[1])

    def test_similarity_matrix_diag(self):
        m = self.model.similarity_matrix(["docker", "docker", "redis"])
        self.assertAlmostEqual(m[0][0], 1.0)
        self.assertGreater(m[0][1], m[0][2])

    def test_save_load(self):
        path = os.path.join(_TMP, "model.json")
        self.model.save(path)
        loaded = L.SentenceTransformer.load(path)
        self.assertEqual(loaded.model_name, self.model.model_name)
        self.assertEqual(loaded.get_sentence_embedding_dimension(), 384)

    def test_fit_sets_df(self):
        model = L.SentenceTransformer("oktimas-mini-l6-h256")
        model.fit(CORPUS)
        self.assertGreater(len(model.encoder.df), 5)


class TestModelCards(unittest.TestCase):
    def test_four_cards(self):
        self.assertEqual(len(L.MODEL_CARDS), 4)

    def test_load_model(self):
        self.assertIsInstance(L.load_model("oktimas-char-h128"), L.SentenceTransformer)

    def test_card_dims(self):
        for name, card in L.MODEL_CARDS.items():
            self.assertEqual(L.SentenceTransformer(name).get_sentence_embedding_dimension(),
                             card["dim"])

    def test_unknown_model_defaults(self):
        self.assertEqual(L.SentenceTransformer("some/unknown").dim, 384)


class TestSearch(unittest.TestCase):
    def setUp(self):
        self.model = L.SentenceTransformer(L._DEFAULT_MODEL, corpus=CORPUS)

    def test_semantic_search_order(self):
        hits = L.semantic_search(CORPUS[0], CORPUS, self.model, top_k=3)
        self.assertEqual(hits[0]["corpus_id"], 0)
        self.assertGreaterEqual(hits[0]["score"], hits[1]["score"])

    def test_semantic_search_top_k(self):
        self.assertEqual(len(L.semantic_search("docker", CORPUS, self.model, top_k=2)), 2)

    def test_semantic_search_keys(self):
        hit = L.semantic_search("docker", CORPUS, self.model, top_k=1)[0]
        self.assertEqual({"corpus_id", "score", "text"}, set(hit))

    def test_paraphrase_mining_sorted(self):
        pairs = L.paraphrase_mining(self.model, CORPUS, min_score=0.0)
        scores = [p[0] for p in pairs]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_paraphrase_mining_filter(self):
        low = L.paraphrase_mining(self.model, CORPUS, min_score=0.0)
        high = L.paraphrase_mining(self.model, CORPUS, min_score=0.9)
        self.assertGreaterEqual(len(low), len(high))


class TestMetrics(unittest.TestCase):
    def test_spearman_monotonic(self):
        self.assertAlmostEqual(L.spearman([1, 2, 3, 4], [10, 20, 30, 40]), 1.0)

    def test_spearman_inverse(self):
        self.assertAlmostEqual(L.spearman([1, 2, 3, 4], [4, 3, 2, 1]), -1.0)

    def test_spearman_ties(self):
        self.assertAlmostEqual(L.spearman([1, 1, 2, 2], [5, 5, 9, 9]), 1.0)

    def test_spearman_short(self):
        self.assertEqual(L.spearman([1], [2]), 0.0)

    def test_pearson_identical(self):
        self.assertAlmostEqual(L.pearson([1, 2, 3], [1, 2, 3]), 1.0)

    def test_pearson_constant(self):
        self.assertEqual(L.pearson([1, 1, 1], [1, 2, 3]), 0.0)

    def test_average_precision_perfect(self):
        self.assertAlmostEqual(L.average_precision([1, 1], [0.9, 0.8]), 1.0)

    def test_average_precision_none(self):
        self.assertEqual(L.average_precision([0, 0], [0.9, 0.8]), 0.0)

    def test_average_precision_partial(self):
        ap = L.average_precision([1, 0, 1], [0.9, 0.8, 0.1])
        self.assertTrue(0.0 < ap < 1.0)


class TestEvaluators(unittest.TestCase):
    def setUp(self):
        self.model = L.SentenceTransformer(L._DEFAULT_MODEL, corpus=CORPUS)
        self.pairs = [(CORPUS[0], "docker image build error", 5.0),
                      (CORPUS[1], "kubernetes pod restarting", 4.0),
                      (CORPUS[0], "redis eviction policy", 0.5)]

    def test_similarity_evaluator(self):
        out = L.EmbeddingSimilarityEvaluator(self.model, self.pairs)()
        self.assertEqual({"spearman", "pearson", "n"}, set(out))
        self.assertEqual(out["n"], 3)

    def test_triplet_evaluator(self):
        out = L.TripletEvaluator(self.model, [("docker build", CORPUS[0], CORPUS[5])])()
        self.assertEqual(out["n"], 1)
        self.assertTrue(0.0 <= out["accuracy"] <= 1.0)

    def test_binary_evaluator(self):
        out = L.BinaryClassificationEvaluator(
            self.model, [(a, b, 1 if g >= 3 else 0) for a, b, g in self.pairs])()
        self.assertEqual({"ap", "accuracy@0.5", "n"}, set(out))

    def test_evaluate_dispatch(self):
        out = L.evaluate(self.model, {"type": "similarity", "samples": self.pairs})
        self.assertIn("spearman", out)

    def test_evaluate_unknown(self):
        with self.assertRaises(ValueError):
            L.evaluate(self.model, {"type": "nope", "samples": []})


class TestTripletAdapter(unittest.TestCase):
    def setUp(self):
        self.model = L.SentenceTransformer(L._DEFAULT_MODEL, corpus=CORPUS)
        self.triplets = [("docker build fails", CORPUS[0], CORPUS[5]),
                         ("postgres slow query", CORPUS[2], CORPUS[3])]
        self.adapter = L.TripletAdapter(self.model, lr=0.1, margin=0.2, epochs=5)

    def test_fit_keys(self):
        out = self.adapter.fit(self.triplets)
        self.assertEqual({"before", "after", "epochs", "n"}, set(out))

    def test_fit_not_worse(self):
        out = self.adapter.fit(self.triplets)
        self.assertGreaterEqual(out["after"], out["before"])

    def test_trained_flag(self):
        self.adapter.fit(self.triplets)
        self.assertTrue(self.adapter.trained)

    def test_transform_normalized(self):
        self.assertAlmostEqual(L.norm(self.adapter.transform(self.model.encode("docker"))), 1.0)

    def test_encode_matches_transform(self):
        self.assertEqual(self.adapter.encode("docker build"),
                         self.adapter.transform(self.model.encode("docker build")))


class TestEmbeddingStore(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(_TMP, f"store_{id(self)}.json")
        self.model = L.SentenceTransformer(L._DEFAULT_MODEL, corpus=CORPUS)
        self.store = L.EmbeddingStore(self.path, dim=384)
        for i, doc in enumerate(CORPUS[:3]):
            self.store.put(f"d{i}", self.model.encode(doc), {"text": doc})

    def test_put_get(self):
        self.assertIsNotNone(self.store.get("d0"))
        self.assertIsNone(self.store.get("nope"))

    def test_len_keys(self):
        self.assertEqual(len(self.store), 3)
        self.assertEqual(self.store.keys(), ["d0", "d1", "d2"])

    def test_search_top1(self):
        self.assertEqual(self.store.search(self.model.encode(CORPUS[0]), 1)[0]["key"], "d0")

    def test_delete(self):
        self.assertTrue(self.store.delete("d1"))
        self.assertFalse(self.store.delete("d1"))

    def test_flush_and_reload(self):
        self.store.flush()
        self.assertTrue(Path(self.path).exists())
        reopened = L.EmbeddingStore(self.path)
        self.assertEqual(len(reopened), 3)

    def test_stats(self):
        self.assertEqual(self.store.stats()["keys"], 3)

    def test_dim_slice(self):
        small = L.EmbeddingStore(os.path.join(_TMP, "small.json"), dim=32)
        small.put("x", [0.1] * 384)
        self.assertEqual(len(small.get("x")["vec"]), 32)

    def test_search_empty_store(self):
        empty = L.EmbeddingStore(os.path.join(_TMP, "empty.json"))
        self.assertEqual(empty.search([0.1] * 384), [])


class TestToolAndRouter(unittest.TestCase):
    def test_check(self):
        self.assertIn("ST-EMBED LAYER", L.tool_st_embed("check"))

    def test_models(self):
        self.assertIn("4 model cards", L.tool_st_embed("models"))

    def test_encode(self):
        self.assertIn("dim=384", L.tool_st_embed("encode", text="docker build"))

    def test_encode_missing(self):
        self.assertIn("❌", L.tool_st_embed("encode"))

    def test_similarity(self):
        self.assertIn("cosine=", L.tool_st_embed("similarity",
                                                text="docker build|||docker build"))

    def test_similarity_bad_format(self):
        self.assertIn("❌", L.tool_st_embed("similarity", text="only one"))

    def test_search(self):
        out = L.tool_st_embed("search", query="docker build",
                              corpus="\n".join(CORPUS))
        self.assertIn("top", out)

    def test_search_missing(self):
        self.assertIn("❌", L.tool_st_embed("search"))

    def test_mine(self):
        out = L.tool_st_embed("mine", text="docker build fails|||docker build error")
        self.assertIn("paraphrase", out)

    def test_mine_needs_two(self):
        self.assertIn("❌", L.tool_st_embed("mine", text="only one"))

    def test_stats(self):
        self.assertIn("encoded", L.tool_st_embed("stats"))

    def test_verify(self):
        self.assertIn("ok", L.tool_st_embed("verify"))

    def test_unknown_op(self):
        self.assertIn("❌", L.tool_st_embed("bogus"))

    def test_router_unrelated(self):
        self.assertIsNone(L.handle_st_embed_command("hello world"))

    def test_router_check(self):
        self.assertIn("ST-EMBED", L.handle_st_embed_command("st_embed"))

    def test_router_encode(self):
        self.assertIn("dim=", L.handle_st_embed_command("st_embed encode docker build"))

    def test_router_search(self):
        out = L.handle_st_embed_command("st_embed search docker | nginx 502 | redis evict")
        self.assertIn("top", out)

    def test_router_unknown_sub(self):
        self.assertIn("❌", L.handle_st_embed_command("st_embed nope"))

    def test_info(self):
        info = L.st_embed_get_info()
        self.assertEqual(info["upstream"], "UKPLab/sentence-transformers")
        self.assertEqual(len(info["models"]), 4)


class TestAudit(unittest.TestCase):
    def test_tail_has_entries(self):
        L._audit("unit", n=1)
        self.assertTrue(L.audit_tail(5))

    def test_verify_ok(self):
        self.assertTrue(L.audit_verify()["ok"])

    def test_text_redacted(self):
        L._audit("redact", text="secret prompt")
        last = L.audit_tail(1)[0]
        self.assertIn("<redacted", last["text"])
        self.assertNotIn("secret prompt", json.dumps(last))

    def test_chain_detects_tamper(self):
        L._audit("tamper", n=1)
        path = Path(os.environ["OKTIMAS_ST_EMBED_AUDIT"])
        original = path.read_text(encoding="utf-8")
        lines = original.splitlines()
        rec = json.loads(lines[-1])
        rec["n"] = 999
        lines[-1] = json.dumps(rec)
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        try:
            self.assertFalse(L.audit_verify()["ok"])
        finally:
            path.write_text(original, encoding="utf-8")

    def test_limit(self):
        for i in range(5):
            L._audit("limit", i=i)
        self.assertLessEqual(len(L.audit_tail(2)), 2)


class TestStats(unittest.TestCase):
    def test_view_keys(self):
        self.assertTrue({"version", "models", "encoded", "searches"}
                        .issubset(L.stats_view()))

    def test_bump_increments(self):
        before = L.stats_view()["encoded"]
        L._bump("encoded", chars=10)
        self.assertGreater(L.stats_view()["encoded"], before)

    def test_persist_writes_file(self):
        L._bump("encoded")
        L._persist_stats(force=True)
        self.assertTrue(Path(os.environ["OKTIMAS_ST_EMBED_STATE"]).exists())

    def test_reset(self):
        L._bump("encoded")
        L.reset_stats()
        self.assertEqual(L.stats_view()["encoded"], 0)


class TestDemoAndBench(unittest.TestCase):
    def test_demo_checks(self):
        out = L.demo()
        self.assertTrue(all(out["checks"].values()),
                        [k for k, v in out["checks"].items() if not v])

    def test_demo_eval(self):
        out = L.demo()
        self.assertGreater(out["eval"]["similarity"]["spearman"], 0.3)

    def test_bench(self):
        out = L.bench(30)
        self.assertEqual(out["docs"], 30)
        self.assertIn("oktimas-base-l12-h384", out)
        self.assertEqual(out["oktimas-base-l12-h384"]["dim"], 384)


class TestConcurrency(unittest.TestCase):
    def test_parallel_encode(self):
        model = L.SentenceTransformer("oktimas-mini-l6-h256", corpus=CORPUS)
        results, errors = [], []

        def work(i):
            try:
                results.append(model.encode(f"docker build {i}"))
            except Exception as exc:                     # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=work, args=(i,)) for i in range(6)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(errors, [])
        self.assertEqual(len(results), 6)


if __name__ == "__main__":
    unittest.main()
