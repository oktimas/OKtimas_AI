"""GPTCache layer tests — MIT native port (repo #44).

Verifies the semantic cache end-to-end: prompt normalization, content-token
similarity, hashing embeddings, cache-key/scope isolation, exact + semantic
hits, precision on distractors, TTL (fixed + sliding), LRU/LFU/FIFO/bytes
eviction, JSON + SQLite persistence, stats/cost accounting, hash-chained
redacted audit, tool + command router and thread safety.
"""
import json
import os
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import gptcache_layer as G


class CacheTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        p = patch.dict(os.environ, {
            "OKTIMAS_GPTCACHE_STATE": str(self.root / "state.json"),
            "OKTIMAS_GPTCACHE_AUDIT": str(self.root / "audit.jsonl"),
            "OKTIMAS_GPTCACHE_BACKEND": "json",
        })
        p.start()
        self.addCleanup(p.stop)
        self.now = {"t": 1_700_000_000.0}
        self.cache = G.GptCache(path=self.root / "state.json",
                                clock=lambda: self.now["t"])
        self.addCleanup(G.reset_cache, None)

    def make(self, **kwargs):
        kwargs.setdefault("path", self.root / "other.json")
        kwargs.setdefault("clock", lambda: self.now["t"])
        return G.GptCache(**kwargs)


# --------------------------------------------------------------- text helpers
class NormalizeTests(CacheTestCase):
    def test_case_and_space_collapse(self):
        self.assertEqual(G.normalize_prompt("  Hello   WORLD  "), "hello world")

    def test_edge_punctuation_stripped(self):
        self.assertEqual(G.normalize_prompt("What is AI?!"), "what is ai")

    def test_inner_punctuation_kept(self):
        self.assertEqual(G.normalize_prompt("a, b, c"), "a, b, c")

    def test_unicode_nfkc(self):
        self.assertEqual(G.normalize_prompt("Ｈｅｌｌｏ"), "hello")

    def test_empty(self):
        self.assertEqual(G.normalize_prompt(""), "")
        self.assertEqual(G.normalize_prompt(None), "")

    def test_urdu_text_preserved(self):
        out = G.normalize_prompt("Salam  KAISE ho")
        self.assertIn("kaise", out)


class LexicalTests(CacheTestCase):
    def test_content_tokens_drop_stopwords(self):
        toks = G.content_tokens("how do i reset my password")
        self.assertIn("reset", toks)
        self.assertIn("password", toks)
        self.assertNotIn("how", toks)
        self.assertNotIn("my", toks)

    def test_plural_stemming(self):
        toks = G.content_tokens("vector databases")
        self.assertIn("database", toks)
        self.assertNotIn("databases", toks)

    def test_synonym_mapping(self):
        self.assertIn("summarize", G.content_tokens("summarise this article"))

    def test_contraction_expansion(self):
        self.assertIn("weather", G.content_tokens("what's the weather today"))

    def test_identical_scores_one(self):
        self.assertAlmostEqual(G.lexical_score("reset password", "reset password"),
                               1.0, places=6)

    def test_entity_swap_scores_low(self):
        self.assertLess(G.lexical_score("what is the capital of france",
                                        "what is the capital of spain"), 0.5)

    def test_unrelated_scores_zero(self):
        self.assertEqual(G.lexical_score("reset my password",
                                         "capital of france"), 0.0)

    def test_longer_tokens_weigh_more(self):
        a = G.content_tokens("security practices")
        self.assertGreater(a["security"], a["best"] if "best" in a else 1.0)


class EmbeddingTests(CacheTestCase):
    def test_dim(self):
        self.assertEqual(len(G.embed("hello world")), G.EMBED_DIM_DEFAULT)

    def test_unit_norm(self):
        vec = G.embed("how do i reset my password")
        norm = sum(v * v for v in vec) ** 0.5
        self.assertAlmostEqual(norm, 1.0, places=5)

    def test_deterministic(self):
        self.assertEqual(G.embed("same text twice"), G.embed("same text twice"))

    def test_empty_text_is_zero_vector(self):
        self.assertEqual(sum(abs(v) for v in G.embed("   ")), 0.0)

    def test_similar_closer_than_different(self):
        base = G.embed("how do i reset my password")
        near = G.embed("how can i reset my password")
        far = G.embed("capital of france")
        near_cos = G._cosine(base, near)
        far_cos = G._cosine(base, far)
        self.assertGreater(near_cos, far_cos)

    def test_custom_dim(self):
        self.assertEqual(len(G.embed("x y z", 64)), 64)


class SimilarityTests(CacheTestCase):
    def test_breakdown_keys(self):
        score = G.similarity_score("a b", "a b")
        self.assertEqual(set(score), {"score", "lexical", "cosine"})

    def test_paraphrase_beats_distractor(self):
        para = G.similarity_score("how to install docker on windows",
                                  "how do i install docker on windows")
        dist = G.similarity_score("how to install docker on windows",
                                  "how to uninstall docker on windows")
        self.assertGreater(para["score"], dist["score"])
        self.assertGreater(para["score"], G.THRESHOLD_DEFAULT)
        self.assertLess(dist["score"], G.THRESHOLD_DEFAULT)

    def test_identical_is_max(self):
        self.assertAlmostEqual(G.similarity_score("reset password",
                                                  "reset password")["score"],
                               1.0, places=4)

    def test_combined_weights(self):
        self.assertAlmostEqual(G.SIM_LEX_WEIGHT + G.SIM_COS_WEIGHT, 1.0)


class MaskTests(CacheTestCase):
    def test_openai_style_key_masked(self):
        out = G.mask_secrets("key sk-abcdefghijklmnop done")
        self.assertIn("sk-a", out)
        self.assertNotIn("sk-abcdefghij", out)

    def test_assignment_masked(self):
        out = G.mask_secrets("api_key=supersecret123")
        self.assertNotIn("supersecret", out)
        self.assertIn("api_key=", out)

    def test_bearer_masked(self):
        out = G.mask_secrets("Authorization: Bearer abcdefghijklmnop")
        self.assertNotIn("abcdefghijkl", out)

    def test_plain_text_untouched(self):
        self.assertEqual(G.mask_secrets("hello world"), "hello world")


# -------------------------------------------------------------------- scope
class KeyScopeTests(CacheTestCase):
    def test_cache_key_stable(self):
        self.assertEqual(G.cache_key("s", "Hello  World"),
                         G.cache_key("s", "hello world"))

    def test_cache_key_differs_by_prompt(self):
        self.assertNotEqual(G.cache_key("s", "one"), G.cache_key("s", "two"))

    def test_cache_key_differs_by_scope(self):
        self.assertNotEqual(G.cache_key("a", "same"), G.cache_key("b", "same"))

    def test_cache_key_rejects_empty(self):
        with self.assertRaises(ValueError):
            G.cache_key("s", "   ")

    def test_scope_differs_by_model(self):
        a = G.scope_key("ns", "gpt-4o", "", {})
        b = G.scope_key("ns", "llama-3", "", {})
        self.assertNotEqual(a, b)

    def test_scope_differs_by_system_prompt(self):
        a = G.scope_key("ns", "m", "you are helpful", {})
        b = G.scope_key("ns", "m", "you are terse", {})
        self.assertNotEqual(a, b)

    def test_scope_differs_by_params(self):
        a = G.scope_key("ns", "m", "", {"temperature": 0.0})
        b = G.scope_key("ns", "m", "", {"temperature": 1.0})
        self.assertNotEqual(a, b)

    def test_scope_differs_by_ns(self):
        self.assertNotEqual(G.scope_key("a", "m", "", {}),
                            G.scope_key("b", "m", "", {}))

    def test_canon_params_order_insensitive(self):
        self.assertEqual(G.canon_params({"a": 1, "b": 2}),
                         G.canon_params({"b": 2, "a": 1}))

    def test_canon_params_numeric_normalisation(self):
        self.assertEqual(G.canon_params({"temperature": 0})["temperature"],
                         G.canon_params({"temperature": 0.0})["temperature"])

    def test_canon_params_from_json(self):
        self.assertEqual(G.canon_params('{"max_tokens": 10}'),
                         {"max_tokens": 10.0})

    def test_canon_params_rejects_list(self):
        with self.assertRaises(ValueError):
            G.canon_params([1, 2])


class InvertedIndexTests(CacheTestCase):
    def test_tokens_recorded(self):
        self.cache.put("how do i reset my password", "A1")
        entry = list(self.cache.entries.values())[0]
        self.assertIn("reset", entry["tokens"])
        self.assertIn("prompt_norm", entry)

    def test_token_index_drops_on_delete(self):
        rec = self.cache.put("unique zebra token", "A1")
        self.cache.delete(rec["key"])
        self.assertEqual(self.cache.entries, {})
        self.cache.put("unique zebra token", "A2")
        self.assertEqual(len(self.cache.entries), 1)


# --------------------------------------------------------------------- write
class PutLookupTests(CacheTestCase):
    def test_put_then_exact_hit(self):
        self.cache.put("how do i reset my password", "Answer A")
        res = self.cache.lookup("how do i reset my password")
        self.assertTrue(res["hit"])
        self.assertEqual(res["match"], "exact")
        self.assertEqual(res["entry"]["response"], "Answer A")

    def test_exact_hit_is_case_insensitive(self):
        self.cache.put("Reset My Password", "A")
        self.assertTrue(self.cache.lookup("  reset   my password "))

    def test_miss_on_unrelated_prompt(self):
        self.cache.put("how do i reset my password", "A")
        res = self.cache.lookup("what is the capital of france")
        self.assertFalse(res["hit"])
        self.assertEqual(res["match"], "miss")

    def test_semantic_paraphrase_hit(self):
        self.cache.put("how to install docker on windows", "docker-steps")
        res = self.cache.lookup("how do i install docker on windows")
        self.assertTrue(res["hit"])
        self.assertEqual(res["match"], "semantic")
        self.assertEqual(res["entry"]["response"], "docker-steps")
        self.assertGreater(res["similarity"], G.THRESHOLD_DEFAULT)

    def test_entity_swap_is_not_a_hit(self):
        self.cache.put("what is the capital of france", "paris")
        res = self.cache.lookup("what is the capital of spain")
        self.assertFalse(res["hit"])

    def test_uninstall_is_not_install(self):
        self.cache.put("how to install docker on windows", "install-steps")
        self.assertFalse(self.cache.lookup("how to uninstall docker on windows")["hit"])

    def test_model_isolation(self):
        self.cache.put("explain vector search", "gpt-answer", model="gpt-4o")
        self.assertFalse(self.cache.lookup("explain vector search",
                                          model="llama-3")["hit"])
        self.assertTrue(self.cache.lookup("explain vector search",
                                         model="gpt-4o")["hit"])

    def test_params_isolation(self):
        self.cache.put("summarize this", "t0", params={"temperature": 0.0})
        self.assertFalse(self.cache.lookup("summarize this",
                                          params={"temperature": 1.0})["hit"])

    def test_system_prompt_isolation(self):
        self.cache.put("hi", "a", system="be brief")
        self.assertFalse(self.cache.lookup("hi", system="be funny")["hit"])

    def test_namespace_isolation(self):
        self.cache.put("hi", "a", ns="alpha")
        self.assertFalse(self.cache.lookup("hi", ns="beta")["hit"])
        self.assertTrue(self.cache.lookup("hi", ns="alpha")["hit"])

    def test_overwrite_updates_response(self):
        self.cache.put("hi", "v1")
        self.cache.put("hi", "v2")
        self.assertEqual(self.cache.lookup("hi")["entry"]["response"], "v2")
        self.assertEqual(len(self.cache.entries), 1)

    def test_put_rejects_empty_prompt(self):
        with self.assertRaises(ValueError):
            self.cache.put("   ", "x")

    def test_put_rejects_huge_prompt(self):
        with self.assertRaises(ValueError):
            self.cache.put("a" * (G.MAX_TEXT + 1), "x")

    def test_put_rejects_huge_response(self):
        with self.assertRaises(ValueError):
            self.cache.put("hi", "b" * (G.MAX_RESPONSE + 1))

    def test_threshold_one_blocks_paraphrase(self):
        self.cache.put("how to install docker on windows", "A")
        res = self.cache.lookup("how do i install docker on windows",
                                threshold=1.0)
        self.assertFalse(res["hit"])

    def test_exact_mode_blocks_paraphrase(self):
        self.cache.configure("default", eval_mode="exact")
        self.cache.put("how to install docker on windows", "A")
        self.assertFalse(self.cache.lookup("how do i install docker on windows")["hit"])
        self.assertTrue(self.cache.lookup("how to install docker on windows")["hit"])

    def test_semantic_mode_still_exact_first(self):
        self.cache.configure("default", eval_mode="semantic")
        self.cache.put("hello there", "A")
        self.assertEqual(self.cache.lookup("hello there")["match"], "exact")

    def test_put_many(self):
        out = self.cache.put_many([("a", "1"), ("b", "2")])
        self.assertEqual(out["added"], 2)
        self.assertTrue(self.cache.lookup("a")["hit"])

    def test_warm_from_pairs(self):
        out = self.cache.warm([("warm one", "1"), ("warm two", "2")])
        self.assertEqual(out["warmed"], 2)
        self.assertTrue(self.cache.lookup("warm one")["hit"])

    def test_warm_from_json_text(self):
        payload = json.dumps({"entries": [{"prompt": "json warm",
                                          "response": "JW"}]})
        out = self.cache.warm(payload)
        self.assertEqual(out["warmed"], 1)
        self.assertEqual(self.cache.lookup("json warm")["entry"]["response"],
                         "JW")

    def test_search_returns_ranked_rows(self):
        self.cache.put("reset my password", "A")
        self.cache.put("capital of france", "B")
        rows = self.cache.search("reset my password", k=2)
        self.assertEqual(rows[0]["key"], self.cache.lookup("reset my password")["key"])

    def test_list_entries_filters_ns(self):
        self.cache.put("a", "1", ns="alpha")
        self.cache.put("b", "2", ns="beta")
        self.assertEqual(len(self.cache.list_entries("alpha")), 1)


# ----------------------------------------------------------------- TTL/evict
class TtlTests(CacheTestCase):
    def test_ttl_expiry(self):
        self.cache.put("short lived", "A", ttl=10)
        self.now["t"] += 11
        self.assertFalse(self.cache.lookup("short lived")["hit"])

    def test_ttl_before_expiry_hits(self):
        self.cache.put("short lived", "A", ttl=10)
        self.now["t"] += 5
        self.assertTrue(self.cache.lookup("short lived")["hit"])

    def test_sliding_refresh_extends(self):
        self.cache.put("sliding", "A", ttl=10)
        self.now["t"] += 6
        self.assertTrue(self.cache.lookup("sliding")["hit"])
        self.now["t"] += 8            # 14 > 10 but < 16 (refreshed)
        self.assertTrue(self.cache.lookup("sliding")["hit"])

    def test_fixed_ttl_does_not_refresh(self):
        self.cache.configure("default", sliding=False)
        self.cache.put("fixed", "A", ttl=10)
        self.now["t"] += 6
        self.assertTrue(self.cache.lookup("fixed")["hit"])
        self.now["t"] += 5            # 11 > 10
        self.assertFalse(self.cache.lookup("fixed")["hit"])

    def test_expired_entry_counted(self):
        self.cache.put("short lived", "A", ttl=1)
        self.now["t"] += 5
        self.cache.lookup("short lived")
        self.assertGreaterEqual(self.cache.stats["expired"], 1)

    def test_evict_force_drops_expired(self):
        self.cache.put("short lived", "A", ttl=1)
        self.now["t"] += 5
        out = self.cache.evict(force=True)
        self.assertGreaterEqual(out["removed"], 1)
        self.assertEqual(len(self.cache.entries), 0)


class EvictionTests(CacheTestCase):
    def test_lru_evicts_least_recently_used(self):
        cache = self.make(policy="lru")
        cache.configure("default", max_entries=3)
        for name in ("a", "b", "c"):
            cache.put(f"question {name}", name)
            self.now["t"] += 1
        cache.lookup("question a")
        cache.put("question d", "d")
        prompts = {e["prompt_preview"] for e in cache.entries.values()}
        self.assertEqual(len(cache.entries), 3)
        self.assertIn("question a", prompts)
        self.assertNotIn("question b", prompts)

    def test_lfu_evicts_lowest_hits(self):
        cache = self.make(policy="lfu")
        cache.configure("default", max_entries=3)
        for name in ("a", "b", "c"):
            cache.put(f"question {name}", name)
            self.now["t"] += 1
        cache.lookup("question b")
        cache.lookup("question b")
        cache.lookup("question a")
        cache.put("question d", "d")
        prompts = {e["prompt_preview"] for e in cache.entries.values()}
        self.assertNotIn("question c", prompts)
        self.assertIn("question b", prompts)

    def test_fifo_evicts_oldest_created(self):
        cache = self.make(policy="fifo")
        cache.configure("default", max_entries=3)
        for name in ("a", "b", "c"):
            cache.put(f"question {name}", name)
            self.now["t"] += 1
        cache.lookup("question a")
        cache.put("question d", "d")
        prompts = {e["prompt_preview"] for e in cache.entries.values()}
        self.assertNotIn("question a", prompts)
        self.assertIn("question b", prompts)

    def test_max_bytes_evicts(self):
        cache = self.make()
        cache.configure("default", max_bytes=400)
        cache.put("q1 " + "x" * 200, "R" * 200)
        cache.put("q2 " + "y" * 200, "R" * 200)
        self.assertLessEqual(len(cache.entries), 1)

    def test_namespace_cap_is_independent(self):
        cache = self.make()
        cache.configure("small", max_entries=1)
        cache.put("one", "1", ns="small")
        cache.put("two", "2", ns="small")
        cache.put("three", "3", ns="big")
        self.assertEqual(len([e for e in cache.entries.values()
                              if e["ns"] == "small"]), 1)
        self.assertEqual(len([e for e in cache.entries.values()
                              if e["ns"] == "big"]), 1)


# --------------------------------------------------------------- persistence
class PersistenceTests(CacheTestCase):
    def test_json_roundtrip(self):
        self.cache.put("persist me", "PY", model="m", tokens_in=5,
                       tokens_out=7, cost=0.01)
        self.cache.flush()
        reloaded = self.make(path=self.root / "state.json")
        self.assertEqual(len(reloaded.entries), 1)
        res = reloaded.lookup("persist me", model="m")
        self.assertTrue(res["hit"])
        self.assertEqual(res["entry"]["response"], "PY")

    def test_sqlite_roundtrip(self):
        path = self.root / "sql.json"
        cache = G.GptCache(path=path, backend="sqlite",
                           clock=lambda: self.now["t"])
        cache.put("sqlite entry", "SQL", model="m")
        cache.flush()
        reloaded = G.GptCache(path=path, backend="sqlite",
                              clock=lambda: self.now["t"])
        self.assertEqual(len(reloaded.entries), 1)
        self.assertTrue(reloaded.lookup("sqlite entry", model="m")["hit"])

    def test_sqlite_file_extension(self):
        cache = G.GptCache(path=self.root / "thing.json", backend="sqlite")
        self.assertTrue(str(cache.backend.path).endswith(".sqlite"))

    def test_sqlite_semantic_after_reload(self):
        path = self.root / "sem.json"
        cache = G.GptCache(path=path, backend="sqlite",
                           clock=lambda: self.now["t"])
        cache.put("how to install docker on windows", "steps")
        cache.flush()
        reloaded = G.GptCache(path=path, backend="sqlite",
                              clock=lambda: self.now["t"])
        res = reloaded.lookup("how do i install docker on windows")
        self.assertTrue(res["hit"])
        self.assertEqual(res["match"], "semantic")

    def test_corrupt_state_is_survivable(self):
        path = self.root / "broken.json"
        path.write_text("{not json at all", encoding="utf-8")
        cache = self.make(path=path)
        self.assertEqual(cache.entries, {})
        cache.put("still works", "yes")
        self.assertTrue(cache.lookup("still works")["hit"])

    def test_namespace_config_persists(self):
        self.cache.configure("tuned", threshold=0.9, ttl=60, policy="lfu")
        self.cache.flush()
        reloaded = self.make(path=self.root / "state.json")
        conf = reloaded.conf("tuned")
        self.assertEqual(conf["threshold"], 0.9)
        self.assertEqual(conf["ttl"], 60.0)
        self.assertEqual(conf["policy"], "lfu")

    def test_stats_persist(self):
        self.cache.put("counted", "A")
        self.cache.lookup("counted")
        self.cache.flush()
        reloaded = self.make(path=self.root / "state.json")
        self.assertGreaterEqual(reloaded.stats["lookups"], 1)
        self.assertGreaterEqual(reloaded.stats["hits_exact"], 1)

    def test_export_import(self):
        self.cache.put("exported prompt", "EX")
        payload = self.cache.export_ns("")
        fresh = self.make(path=self.root / "fresh.json")
        out = fresh.import_entries(payload)
        self.assertEqual(out["imported"], 1)
        self.assertTrue(fresh.lookup("exported prompt")["hit"])

    def test_import_rejects_bad_payload(self):
        with self.assertRaises(ValueError):
            self.cache.import_entries({"nope": 1})


# -------------------------------------------------------------------- stats
class StatsTests(CacheTestCase):
    def test_counts_and_hit_rate(self):
        self.cache.put("a prompt", "A")
        self.cache.lookup("a prompt")
        self.cache.lookup("never stored")
        view = self.cache.stats_view()
        self.assertEqual(view["stats"]["lookups"], 2)
        self.assertEqual(view["stats"]["hits_exact"], 1)
        self.assertEqual(view["stats"]["misses"], 1)
        self.assertEqual(view["hit_rate"], 0.5)

    def test_saved_tokens_and_cost(self):
        self.cache.put("costly", "A", tokens_in=100, tokens_out=200, cost=0.5)
        self.cache.lookup("costly")
        view = self.cache.stats_view()
        self.assertEqual(view["saved_tokens"], 300)
        self.assertAlmostEqual(view["saved_cost"], 0.5, places=6)
        self.assertGreater(view["saved_seconds"], 0)

    def test_per_namespace_breakdown(self):
        self.cache.put("alpha q", "A", ns="alpha")
        self.cache.lookup("alpha q", ns="alpha")
        view = self.cache.stats_view()
        self.assertEqual(view["namespaces"]["alpha"]["hits"], 1)

    def test_bytes_reported(self):
        self.cache.put("some prompt", "response text")
        self.assertGreater(self.cache.stats_view()["bytes"], 0)

    def test_semantic_hits_tracked_separately(self):
        self.cache.put("how to install docker on windows", "A")
        self.cache.lookup("how do i install docker on windows")
        view = self.cache.stats_view()
        self.assertEqual(view["stats"]["hits_semantic"], 1)
        self.assertEqual(view["stats"]["hits_exact"], 0)

    def test_config_invalid_option(self):
        with self.assertRaises(ValueError):
            self.cache.configure("default", nonsense=True)

    def test_config_invalid_policy(self):
        with self.assertRaises(ValueError):
            self.cache.configure("default", policy="random")

    def test_threshold_percent_accepted(self):
        out = self.cache.configure("default", threshold=90)
        self.assertAlmostEqual(out["config"]["threshold"], 0.9)


# ------------------------------------------------------------ delete / clear
class DeleteTests(CacheTestCase):
    def test_delete_by_key(self):
        rec = self.cache.put("delete me", "A")
        self.assertTrue(self.cache.delete(rec["key"]))
        self.assertFalse(self.cache.lookup("delete me")["hit"])
        self.assertFalse(self.cache.delete(rec["key"]))

    def test_clear_requires_confirm(self):
        self.cache.put("keep me", "A")
        out = self.cache.clear("default")
        self.assertFalse(out["ok"])
        self.assertEqual(len(self.cache.entries), 1)

    def test_clear_with_confirm(self):
        self.cache.put("keep me", "A")
        self.cache.put("other ns", "B", ns="beta")
        out = self.cache.clear("default", confirm=True)
        self.assertEqual(out["deleted"], 1)
        self.assertEqual(len(self.cache.entries), 1)

    def test_get_returns_slim_entry(self):
        rec = self.cache.put("get me", "A")
        entry = self.cache.get(rec["key"])
        self.assertEqual(entry["response"], "A")
        self.assertIsNone(self.cache.get("nope"))

    def test_clear_persists(self):
        self.cache.put("gone", "A")
        self.cache.clear("", confirm=True)
        reloaded = self.make(path=self.root / "state.json")
        self.assertEqual(len(reloaded.entries), 0)


# -------------------------------------------------------------------- audit
class AuditTests(CacheTestCase):
    def test_chain_intact(self):
        self.cache.put("audit me", "A")
        self.cache.lookup("audit me")
        out = G.verify_audit()
        self.assertTrue(out["ok"])
        self.assertGreaterEqual(out["entries"], 2)

    def test_tamper_detected(self):
        self.cache.put("a", "1")
        self.cache.put("b", "2")
        path = G.audit_path()
        lines = path.read_text(encoding="utf-8").splitlines()
        rec = json.loads(lines[0])
        rec["fields"]["prompt"] = "tampered"
        lines[0] = json.dumps(rec)
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        self.assertFalse(G.verify_audit()["ok"])

    def test_secrets_never_logged(self):
        self.cache.put("key sk-abcdefghijklmnop", "A")
        text = G.audit_path().read_text(encoding="utf-8")
        self.assertNotIn("abcdefghij", text)

    def test_audit_tail(self):
        self.cache.put("tail test", "A")
        self.assertTrue(G.audit_tail(5))


# --------------------------------------------------------------- tool/router
class ToolTests(CacheTestCase):
    def setUp(self):
        super().setUp()
        G.reset_cache(self.cache)

    def test_check_view(self):
        out = G.tool_gptcache("check")
        self.assertIn("GPTCACHE LAYER", out)

    def test_put_then_get(self):
        out = G.tool_gptcache("put", prompt="tool prompt", response="tool answer")
        self.assertTrue(out.startswith("✅"))
        got = json.loads(G.tool_gptcache("get", prompt="tool prompt")[2:])
        self.assertTrue(got["hit"])
        self.assertEqual(got["entry"]["response"], "tool answer")

    def test_stats_is_json(self):
        data = json.loads(G.tool_gptcache("stats"))
        self.assertIn("hit_rate", data)

    def test_bad_op_does_not_raise(self):
        out = G.tool_gptcache("nonsense")
        self.assertTrue(out.startswith("❌"))

    def test_flush_needs_confirm(self):
        self.cache.put("x", "1")
        self.assertTrue(G.tool_gptcache("flush", confirm=False).startswith("❌"))
        self.assertTrue(G.tool_gptcache("flush", confirm=True).startswith("✅"))

    def test_demo_op(self):
        data = json.loads(G.tool_gptcache("demo")[2:])
        self.assertEqual(data["distractor_false_hits"], 0)
        self.assertEqual(data["isolation_leaks"], 0)

    def test_ns_listing(self):
        self.cache.put("x", "1", ns="alpha")
        data = json.loads(G.tool_gptcache("ns")[2:])
        self.assertIn("alpha", data)

    def test_command_put_and_get(self):
        payload = json.dumps({"prompt": "cli prompt", "response": "CLI"})
        self.assertTrue(G.handle_gptcache_command(
            f"gptcache put default {payload}").startswith("✅"))
        out = G.handle_gptcache_command("gptcache get default cli prompt")
        self.assertIn("CLI", out)

    def test_command_stats(self):
        self.assertIn("hit_rate", G.handle_gptcache_command("gptcache stats"))

    def test_command_unknown_subcommand(self):
        self.assertTrue(G.handle_gptcache_command("gptcache blah").startswith("❌"))

    def test_command_ignores_other_text(self):
        self.assertIsNone(G.handle_gptcache_command("hello world"))

    def test_get_info_shape(self):
        info = G.gptcache_get_info()
        self.assertTrue(info["available"])
        self.assertIn("put", info["capabilities"])


class CachedCallTests(CacheTestCase):
    def test_second_call_is_cached(self):
        G.reset_cache(self.cache)
        calls = {"n": 0}

        def fake_llm(prompt):
            calls["n"] += 1
            return f"answer for {prompt}"

        first = G.cached_call(fake_llm, "what is a vector database",
                              model="m", tokens_in=10, cost=0.02)
        second = G.cached_call(fake_llm, "what is a vector database", model="m")
        self.assertFalse(first["cached"])
        self.assertTrue(second["cached"])
        self.assertEqual(calls["n"], 1)
        self.assertEqual(second["response"], first["response"])

    def test_none_response_rejected(self):
        G.reset_cache(self.cache)
        with self.assertRaises(ValueError):
            G.cached_call(lambda _p: None, "prompt")


# ------------------------------------------------------------- demo/threads
class DemoBenchTests(CacheTestCase):
    def test_demo_measured_quality(self):
        data = G.demo()
        self.assertEqual(data["exact_hit_rate"], 1.0)
        self.assertGreaterEqual(data["paraphrase_hit_rate"], 0.75)
        self.assertEqual(data["distractor_false_hits"], 0)
        self.assertEqual(data["isolation_leaks"], 0)

    def test_bench_smoke(self):
        data = G.bench(entries=50, probes=10)
        self.assertEqual(data["exact_hit_rate"], 1.0)
        self.assertLess(data["exact_avg_ms"], 50)

    def test_concurrent_writes_and_reads(self):
        errors = []

        def worker(i):
            try:
                for j in range(15):
                    self.cache.put(f"thread {i} prompt {j}", f"r{i}-{j}")
                    self.cache.lookup(f"thread {i} prompt {j}")
            except Exception as exc:               # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=worker, args=(i,)) for i in range(6)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(errors, [])
        self.assertEqual(len(self.cache.entries), 90)


if __name__ == "__main__":
    unittest.main(verbosity=2)
