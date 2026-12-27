"""Mem0 native layer tests — Apache-2.0 port (repo #2 upgrade).

Covers the Mem0 contract: add/search/get/update/delete/delete_all/history,
fact extraction (rule + injected LLM), ADD/UPDATE/DELETE/NONE decisions,
scoping (user/agent/run), metadata filters, hybrid search, graph memory,
config, persistence, hash-chained audit, registry tool + router.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

_TMP = tempfile.mkdtemp(prefix="oktimas_mem0_")
os.environ["OKTIMAS_MEM0_STATE"] = str(Path(_TMP) / "state.json")
os.environ["OKTIMAS_MEM0_AUDIT"] = str(Path(_TMP) / "audit.jsonl")

from brain import mem0_layer as M


def fresh(name="t") -> "M.Memory":
    path = Path(tempfile.mkdtemp(prefix="oktimas_mem0_%s_" % name)) / "state.json"
    return M.Memory(M.MemoryConfig(collection=name, enable_graph=True),
                    state_path=path)


class Base(unittest.TestCase):
    def setUp(self):
        M.reset_store_cache()
        self.m = fresh("base")

    def seed(self, text="I like cricket.", user="alice", **kw):
        return self.m.add(text, user_id=user, **kw)


# ---------------------------------------------------------------------------
# module / info
# ---------------------------------------------------------------------------

class TestModuleInfo(Base):
    def test_version(self):
        self.assertTrue(M.VERSION)

    def test_license_apache(self):
        self.assertEqual(M.LICENSE, "Apache-2.0")

    def test_source_upstream(self):
        self.assertIn("mem0ai/mem0", M.SOURCE)

    def test_get_info_name(self):
        self.assertEqual(M.mem0_get_info()["name"], "Mem0")

    def test_get_info_license(self):
        self.assertEqual(M.mem0_get_info()["license"], "Apache-2.0")

    def test_get_info_module(self):
        self.assertEqual(M.mem0_get_info()["module"], "brain.mem0_layer")

    def test_get_info_tool(self):
        self.assertEqual(M.mem0_get_info()["tool"], "mem0_native")

    def test_get_info_router(self):
        self.assertEqual(M.mem0_get_info()["router"], "mem0native")

    def test_features_cover_api(self):
        feats = M.mem0_get_info()["features"]
        for name in ("add", "search", "get_all", "update", "delete",
                     "history", "graph_memory", "metadata_filters"):
            self.assertIn(name, feats)

    def test_usage_mentions_commands(self):
        for word in ("add", "search", "history", "graph", "demo"):
            self.assertIn(word, M._USAGE)


# ---------------------------------------------------------------------------
# config
# ---------------------------------------------------------------------------

class TestConfig(Base):
    def test_default_collection(self):
        self.assertEqual(M.MemoryConfig().collection, "oktimas_mem0")

    def test_default_dim(self):
        self.assertEqual(M.MemoryConfig().embedding_dims, M.EMBED_DIM)

    def test_from_dict_collection_name(self):
        cfg = M.MemoryConfig.from_dict({"vector_store": {
            "provider": "local", "config": {"collection_name": "mine"}}})
        self.assertEqual(cfg.collection, "mine")

    def test_from_dict_graph_store_enables_graph(self):
        cfg = M.MemoryConfig.from_dict({"graph_store": {
            "provider": "local", "config": {}}})
        self.assertTrue(cfg.enable_graph)

    def test_from_dict_graph_none_disables(self):
        cfg = M.MemoryConfig.from_dict({"graph_store": {"provider": "none"}})
        self.assertFalse(cfg.enable_graph)

    def test_from_dict_embedding_dims(self):
        cfg = M.MemoryConfig.from_dict({"embedder": {
            "provider": "hash", "config": {"embedding_dims": 64}}})
        self.assertEqual(cfg.embedding_dims, 64)

    def test_embedding_dims_floor(self):
        cfg = M.MemoryConfig.from_dict({"embedder": {
            "provider": "hash", "config": {"embedding_dims": 1}}})
        self.assertEqual(cfg.embedding_dims, 8)

    def test_from_dict_bad_type_raises(self):
        with self.assertRaises(M.Mem0Error):
            M.MemoryConfig.from_dict("nope")

    def test_to_dict_provider(self):
        d = M.MemoryConfig().to_dict()
        self.assertEqual(d["embedder"]["provider"], "hash")

    def test_create_memory_config_dict(self):
        d = M.create_memory_config(collection="x")
        self.assertIsInstance(d, dict)
        self.assertEqual(d["collection"], "x")

    def test_default_config_has_keys(self):
        for key in ("collection", "embedder", "llm", "vector_store"):
            self.assertIn(key, M.DEFAULT_CONFIG)

    def test_memory_dim_from_config(self):
        m = M.Memory(M.MemoryConfig(collection="d", embedder={
            "provider": "hash", "config": {"embedding_dims": 32}}),
            state_path=Path(tempfile.mkdtemp()) / "s.json")
        self.assertEqual(m.dim, 32)
        self.assertEqual(len(m._vec("a b c")), 32)


# ---------------------------------------------------------------------------
# embedding / similarity
# ---------------------------------------------------------------------------

class TestEmbedding(unittest.TestCase):
    def test_deterministic(self):
        self.assertEqual(M.hash_embed("hello world"), M.hash_embed("hello world"))

    def test_dim(self):
        self.assertEqual(len(M.hash_embed("abc", 64)), 64)

    def test_empty_is_zero(self):
        v = M.hash_embed("")
        self.assertEqual(len(v), M.EMBED_DIM)
        self.assertEqual(sum(v), 0.0)

    def test_l2_normalized(self):
        v = M.hash_embed("alpha beta gamma")
        norm = sum(x * x for x in v) ** 0.5
        self.assertAlmostEqual(norm, 1.0, places=6)

    def test_identical_cosine_one(self):
        a = M.hash_embed("user likes cricket")
        self.assertAlmostEqual(M.cosine(a, a), 1.0, places=6)

    def test_unrelated_low(self):
        a = M.hash_embed("cricket stadium ticket")
        b = M.hash_embed("kubernetes cluster deployment")
        self.assertLess(M.cosine(a, b), 0.5)

    def test_related_higher_than_unrelated(self):
        q = M.hash_embed("cricket")
        rel = M.hash_embed("alice likes cricket")
        unrel = M.hash_embed("weather forecast rain")
        self.assertGreater(M.cosine(q, rel), M.cosine(q, unrel))

    def test_cosine_empty(self):
        self.assertEqual(M.cosine([], [1.0]), 0.0)

    def test_jaccard(self):
        self.assertAlmostEqual(M._jaccard("a b c", "a b c"), 1.0)
        self.assertEqual(M._jaccard("a b", "c d"), 0.0)

    def test_similarity_range(self):
        sim = M._similarity("User likes cricket", "User likes cricket a lot")
        self.assertGreater(sim, 0.6)
        self.assertLessEqual(sim, 1.0)


# ---------------------------------------------------------------------------
# text helpers / fact extraction
# ---------------------------------------------------------------------------

class TestTextHelpers(unittest.TestCase):
    def test_tokens_drop_stopwords(self):
        self.assertEqual(M._tokens("the quick brown fox"), ["quick", "brown", "fox"])

    def test_norm_text(self):
        self.assertEqual(M._norm_text("Hello, World!"), "hello world")

    def test_sentences_split(self):
        self.assertEqual(len(M._sentences("A one. B two! C three?")), 3)

    def test_sentences_skip_short(self):
        self.assertEqual(M._sentences("ok"), [])

    def test_contractions(self):
        self.assertIn("do not", M._expand_contractions("I don't know"))

    def test_third_person_like(self):
        self.assertEqual(M._third_person("I like cricket", "Alice"),
                         "Alice likes cricket")

    def test_third_person_work_at(self):
        self.assertEqual(M._third_person("I work at Acme", "Alice"),
                         "Alice works at Acme")

    def test_third_person_live_in(self):
        self.assertEqual(M._third_person("I live in Karachi", "Alice"),
                         "Alice lives in Karachi")

    def test_third_person_name(self):
        self.assertEqual(M._third_person("My name is Hassan"), "Name is Hassan")

    def test_third_person_my(self):
        self.assertEqual(M._third_person("My laptop is old", "Alice"),
                         "Alice's laptop is old")

    def test_clean_fact_strips_period(self):
        self.assertEqual(M._clean_fact("I like tea."), "User likes tea")

    def test_clean_fact_empty(self):
        self.assertEqual(M._clean_fact("   ... "), "")

    def test_dedupe_key(self):
        self.assertEqual(M._dedupe_key("Hello, World"), "hello world")

    def test_predicate_works_at(self):
        self.assertEqual(M._predicate("Alice works at Acme")[0], "works_at|alice")

    def test_predicate_none(self):
        self.assertIsNone(M._predicate("banana"))

    def test_strip_negation(self):
        text, neg = M._strip_negation("Alice no longer likes cricket")
        self.assertTrue(neg)
        self.assertNotIn("no longer", text)

    def test_contradiction_single_valued(self):
        self.assertTrue(M._contradiction("Alice works at Globex",
                                         "Alice works at Acme"))

    def test_no_contradiction_multivalued(self):
        self.assertFalse(M._contradiction("Alice likes tea", "Alice likes coffee"))


class TestFactExtraction(Base):
    def test_two_sentences_two_facts(self):
        facts = M.rule_extract_facts("I like cricket. I live in Karachi.",
                                     actor="Alice")
        self.assertEqual(len(facts), 2)

    def test_actor_applied(self):
        facts = M.rule_extract_facts("I like cricket.", actor="Alice")
        self.assertTrue(facts[0].startswith("Alice likes"))

    def test_filler_skipped(self):
        self.assertEqual(M.rule_extract_facts("hi"), [])

    def test_question_skipped(self):
        self.assertEqual(M.rule_extract_facts("why?"), [])

    def test_dedupe_within_batch(self):
        facts = M.rule_extract_facts("I like cricket. I like cricket.", actor="A")
        self.assertEqual(len(facts), 1)

    def test_injected_llm_facts(self):
        def llm(prompt):
            return '{"facts": ["Alice prefers dark mode"]}'
        facts = M.extract_facts("anything", llm=llm, actor="Alice")
        self.assertEqual(facts, ["Alice prefers dark mode"])

    def test_injected_llm_bad_json_falls_back(self):
        def llm(prompt):
            return "not json"
        facts = M.extract_facts("I like cricket.", llm=llm, actor="Alice")
        self.assertTrue(facts)

    def test_injected_llm_raises_falls_back(self):
        def llm(prompt):
            raise RuntimeError("boom")
        facts = M.extract_facts("I like cricket.", llm=llm, actor="Alice")
        self.assertTrue(facts)

    def test_normalize_string(self):
        self.assertEqual(M.normalize_messages("hello")[0]["role"], "user")

    def test_normalize_dict(self):
        self.assertEqual(M.normalize_messages({"role": "assistant",
                                              "content": "hi"})[0]["role"],
                         "assistant")

    def test_normalize_empty(self):
        self.assertEqual(M.normalize_messages(""), [])

    def test_normalize_skips_bad(self):
        self.assertEqual(M.normalize_messages([None, 3, {"content": ""}]), [])

    def test_memory_llm_used(self):
        m = M.Memory(M.MemoryConfig(collection="llm"),
                     state_path=Path(tempfile.mkdtemp()) / "s.json",
                     llm=lambda prompt: '{"facts": ["Alice ships weekly"]}')
        res = m.add("whatever", user_id="alice")
        self.assertEqual(res["results"][0]["memory"], "Alice ships weekly")


# ---------------------------------------------------------------------------
# scoping
# ---------------------------------------------------------------------------

class TestScoping(Base):
    def test_add_requires_scope(self):
        with self.assertRaises(M.Mem0Error):
            self.m.add("hello there")

    def test_search_requires_scope(self):
        with self.assertRaises(M.Mem0Error):
            self.m.search("hello")

    def test_delete_all_requires_scope(self):
        with self.assertRaises(M.Mem0Error):
            self.m.delete_all()

    def test_user_isolation(self):
        self.seed("I like cricket.", user="alice")
        self.seed("I like chess.", user="bob")
        self.assertEqual(self.m.search("cricket", user_id="bob")["results"], [])

    def test_agent_isolation(self):
        self.m.add("Deploys on fridays.", agent_id="ops")
        self.assertEqual(self.m.search("fridays", agent_id="dev")["results"], [])
        self.assertTrue(self.m.search("fridays", agent_id="ops")["results"])

    def test_run_isolation(self):
        self.m.add("Step one done.", run_id="r1")
        self.assertEqual(self.m.search("step one", run_id="r2")["results"], [])
        self.assertTrue(self.m.search("step one", run_id="r1")["results"])

    def test_combined_scope(self):
        self.m.add("Scoped fact.", user_id="alice", agent_id="planner")
        self.assertEqual(self.m.search("scoped", user_id="alice",
                                       agent_id="other")["results"], [])
        self.assertTrue(self.m.search("scoped", user_id="alice",
                                      agent_id="planner")["results"])

    def test_get_all_scope(self):
        self.seed("I like cricket.", user="alice")
        self.assertEqual(self.m.get_all(user_id="bob")["count"], 0)
        self.assertEqual(self.m.get_all(user_id="alice")["count"], 1)

    def test_filters_only_get_all(self):
        self.m.add("Fact with meta.", user_id="alice", metadata={"tier": "gold"})
        self.assertEqual(self.m.get_all(filters={"tier": "gold"})["count"], 1)

    def test_blank_scope_string_ignored(self):
        with self.assertRaises(M.Mem0Error):
            self.m.add("x y z", user_id="   ")


# ---------------------------------------------------------------------------
# add / decisions
# ---------------------------------------------------------------------------

class TestAdd(Base):
    def test_add_returns_results(self):
        res = self.seed("I like cricket.")
        self.assertEqual(len(res["results"]), 1)

    def test_add_event_add(self):
        self.assertEqual(self.seed("I like cricket.")["results"][0]["event"], "ADD")

    def test_add_id_is_uuid_hex(self):
        mid = self.seed("I like cricket.")["results"][0]["id"]
        self.assertEqual(len(mid), 32)
        int(mid, 16)

    def test_add_dedupe_noop(self):
        self.seed("I like cricket.")
        res = self.m.add("I like cricket.", user_id="alice")
        self.assertEqual(res["results"][0]["event"], "NONE")

    def test_add_dedupe_keeps_one(self):
        self.seed("I like cricket.")
        self.m.add("I like cricket.", user_id="alice")
        self.assertEqual(self.m.get_all(user_id="alice")["count"], 1)

    def test_add_update_paraphrase(self):
        self.seed("I like cricket.")
        res = self.m.add("I like cricket a lot.", user_id="alice")
        self.assertEqual(res["results"][0]["event"], "UPDATE")

    def test_add_update_replaces_text(self):
        self.seed("I like cricket.")
        self.m.add("I like cricket a lot.", user_id="alice")
        texts = [r["memory"] for r in self.m.get_all(user_id="alice")["results"]]
        self.assertEqual(len(texts), 1)
        self.assertIn("lot", texts[0])

    def test_add_contradiction_deletes_old(self):
        self.seed("I work at Acme.")
        self.m.add("I work at Globex.", user_id="alice")
        texts = [r["memory"].casefold()
                 for r in self.m.get_all(user_id="alice")["results"]]
        self.assertFalse(any("acme" in t for t in texts))
        self.assertTrue(any("globex" in t for t in texts))

    def test_add_contradiction_events(self):
        self.seed("I work at Acme.")
        res = self.m.add("I work at Globex.", user_id="alice")
        events = [r["event"] for r in res["results"]]
        self.assertIn("DELETE", events)
        self.assertIn("ADD", events)

    def test_add_negation_deletes(self):
        self.seed("I like cricket.")
        self.m.add("I no longer like cricket.", user_id="alice")
        self.assertEqual(self.m.get_all(user_id="alice")["count"], 0)

    def test_add_infer_false_raw(self):
        res = self.m.add("raw note: budget 42", user_id="alice", infer=False)
        self.assertEqual(res["results"][0]["memory"], "raw note: budget 42")

    def test_add_infer_false_two_messages(self):
        res = self.m.add([{"role": "user", "content": "one fact here"},
                          {"role": "user", "content": "another fact here"}],
                         user_id="alice", infer=False)
        self.assertEqual(len(res["results"]), 2)

    def test_add_metadata_stored(self):
        self.m.add("I like cricket.", user_id="alice", metadata={"tier": "gold"})
        rec = self.m.get_all(user_id="alice")["results"][0]
        self.assertEqual(rec["metadata"]["tier"], "gold")

    def test_add_memory_type(self):
        self.m.add("I like cricket.", user_id="alice", memory_type="factual")
        rec = self.m.get_all(user_id="alice")["results"][0]
        self.assertEqual(rec["metadata"]["memory_type"], "factual")

    def test_add_agent_recorded(self):
        self.m.add("Deploys on fridays.", agent_id="ops")
        rec = self.m.get_all(agent_id="ops")["results"][0]
        self.assertEqual(rec["agent_id"], "ops")

    def test_add_multiple_facts(self):
        res = self.seed("I like cricket. I live in Karachi.")
        self.assertEqual(len(res["results"]), 2)

    def test_add_empty_messages(self):
        self.assertEqual(self.m.add("", user_id="alice")["results"], [])

    def test_add_assistant_role_history(self):
        self.m.add([{"role": "assistant", "content": "System runs nightly."}],
                   user_id="alice")
        rec = self.m.get_all(user_id="alice")["results"][0]
        hist = self.m.history(rec["id"])
        self.assertEqual(hist[0]["role"], "assistant")

    def test_add_caps_text(self):
        long_text = "word " * 2000
        self.m.add(long_text, user_id="alice", infer=False)
        rec = self.m.get_all(user_id="alice")["results"][0]
        self.assertLessEqual(len(rec["memory"]), M.MAX_TEXT)

    def test_add_stats(self):
        self.seed("I like cricket.")
        self.assertEqual(self.m.stats()["stats"]["add"], 1)


# ---------------------------------------------------------------------------
# search
# ---------------------------------------------------------------------------

class TestSearch(Base):
    def test_search_hit(self):
        self.seed("I like cricket.")
        rows = self.m.search("cricket", user_id="alice")["results"]
        self.assertTrue(rows)
        self.assertIn("cricket", rows[0]["memory"])

    def test_search_ranked_desc(self):
        self.seed("I like cricket.")
        self.m.add("I like tea.", user_id="alice")
        rows = self.m.search("cricket", user_id="alice")["results"]
        self.assertGreaterEqual(rows[0]["score"], rows[-1]["score"])

    def test_search_no_match(self):
        self.seed("I like cricket.")
        self.assertEqual(self.m.search("kubernetes", user_id="alice")["results"], [])

    def test_search_limit(self):
        for i in range(5):
            self.m.add("I like item %d." % i, user_id="alice")
        rows = self.m.search("item", user_id="alice", limit=2)["results"]
        self.assertLessEqual(len(rows), 2)

    def test_search_threshold_high(self):
        self.seed("I like cricket.")
        self.assertEqual(self.m.search("cricket", user_id="alice",
                                       threshold=0.99)["results"], [])

    def test_search_fields(self):
        self.seed("I like cricket.")
        row = self.m.search("cricket", user_id="alice")["results"][0]
        for key in ("id", "memory", "score", "metadata", "created_at"):
            self.assertIn(key, row)

    def test_search_scope_isolated(self):
        self.seed("I like cricket.", user="alice")
        self.assertEqual(self.m.search("cricket", user_id="bob")["results"], [])

    def test_search_metadata_filter(self):
        self.m.add("I like cricket.", user_id="alice", metadata={"tier": "gold"})
        self.m.add("I like tennis.", user_id="alice", metadata={"tier": "silver"})
        rows = self.m.search("like", user_id="alice",
                             filters={"tier": "gold"})["results"]
        self.assertEqual(len(rows), 1)
        self.assertIn("cricket", rows[0]["memory"])

    def test_search_rerank(self):
        self.seed("I like cricket.")
        rows = self.m.search("cricket", user_id="alice", rerank=True)["results"]
        self.assertTrue(rows)

    def test_search_empty_query_raises(self):
        with self.assertRaises(M.Mem0Error):
            self.m.search("", user_id="alice")

    def test_search_limit_clamped(self):
        self.seed("I like cricket.")
        rows = self.m.search("cricket", user_id="alice", limit=9999)["results"]
        self.assertLessEqual(len(rows), 200)

    def test_search_dedupes_same_hash(self):
        self.m.add("same exact text", user_id="alice", infer=False)
        self.m.add("same exact text", user_id="alice", infer=False)
        rows = self.m.search("same exact text", user_id="alice")["results"]
        self.assertEqual(len(rows), 1)

    def test_search_counts(self):
        self.seed("I like cricket.")
        self.m.search("cricket", user_id="alice")
        self.m.search("cricket", user_id="alice")
        self.assertGreaterEqual(self.m.stats()["stats"]["search"], 2)
# ---------------------------------------------------------------------------
# get / update / delete
# ---------------------------------------------------------------------------

class TestCrud(Base):
    def test_get_existing(self):
        mid = self.seed("I like cricket.")["results"][0]["id"]
        self.assertEqual(self.m.get(mid)["memory"], "Alice likes cricket")

    def test_get_missing(self):
        self.assertIsNone(self.m.get("nope"))

    def test_get_all_count(self):
        self.seed("I like cricket. I live in Karachi.")
        self.assertEqual(self.m.get_all(user_id="alice")["count"], 2)

    def test_get_all_limit(self):
        self.seed("I like cricket. I live in Karachi.")
        self.assertEqual(len(self.m.get_all(user_id="alice", limit=1)["results"]), 1)

    def test_update_text(self):
        mid = self.seed("I like cricket.")["results"][0]["id"]
        self.m.update(mid, "Alice likes hockey")
        self.assertEqual(self.m.get(mid)["memory"], "Alice likes hockey")

    def test_update_message(self):
        mid = self.seed("I like cricket.")["results"][0]["id"]
        out = self.m.update(mid, "Alice likes hockey")
        self.assertIn("updated", out["message"])

    def test_update_history(self):
        mid = self.seed("I like cricket.")["results"][0]["id"]
        self.m.update(mid, "Alice likes hockey")
        events = [h["event"] for h in self.m.history(mid)]
        self.assertEqual(events, ["ADD", "UPDATE"])

    def test_update_history_old_new(self):
        mid = self.seed("I like cricket.")["results"][0]["id"]
        self.m.update(mid, {"memory": "Alice likes hockey"})
        last = self.m.history(mid)[-1]
        self.assertIn("cricket", last["old_memory"])
        self.assertIn("hockey", last["new_memory"])

    def test_update_metadata_only(self):
        mid = self.seed("I like cricket.")["results"][0]["id"]
        self.m.update(mid, {"metadata": {"pinned": True}})
        self.assertTrue(self.m.get(mid)["metadata"]["pinned"])

    def test_update_missing_raises(self):
        with self.assertRaises(M.Mem0Error):
            self.m.update("nope", "text")

    def test_update_empty_raises(self):
        mid = self.seed("I like cricket.")["results"][0]["id"]
        with self.assertRaises(M.Mem0Error):
            self.m.update(mid, {})

    def test_delete_removes(self):
        mid = self.seed("I like cricket.")["results"][0]["id"]
        self.m.delete(mid)
        self.assertIsNone(self.m.get(mid))

    def test_delete_missing_raises(self):
        with self.assertRaises(M.Mem0Error):
            self.m.delete("nope")

    def test_delete_keeps_history(self):
        mid = self.seed("I like cricket.")["results"][0]["id"]
        self.m.delete(mid)
        self.assertTrue(self.m.history(mid))

    def test_delete_all_count(self):
        self.seed("I like cricket. I live in Karachi.")
        self.assertEqual(self.m.delete_all(user_id="alice")["deleted"], 2)

    def test_delete_all_leaves_other_users(self):
        self.seed("I like cricket.", user="alice")
        self.seed("I like chess.", user="bob")
        self.m.delete_all(user_id="alice")
        self.assertEqual(self.m.get_all(user_id="bob")["count"], 1)

    def test_users_list(self):
        self.seed("I like cricket.", user="alice")
        self.assertEqual(self.m.users()[0]["user_id"], "alice")

    def test_agents_list(self):
        self.m.add("Deploys on fridays.", agent_id="ops")
        self.assertEqual(self.m.agents()[0]["agent_id"], "ops")

    def test_runs_list(self):
        self.m.add("Step one done.", run_id="r1")
        self.assertEqual(self.m.runs()[0]["run_id"], "r1")

    def test_reset_clears(self):
        self.seed("I like cricket.")
        self.m.reset()
        self.assertEqual(self.m.get_all(user_id="alice")["count"], 0)

    def test_reset_clears_history(self):
        mid = self.seed("I like cricket.")["results"][0]["id"]
        self.m.reset()
        self.assertEqual(self.m.history(mid), [])

    def test_stats_keys(self):
        st = self.m.stats()
        for key in ("version", "memories", "graph", "stats", "state", "dim"):
            self.assertIn(key, st)


# ---------------------------------------------------------------------------
# metadata filters
# ---------------------------------------------------------------------------

class TestFilters(Base):
    def setUp(self):
        super().setUp()
        self.m.add("gold fact", user_id="f", infer=False,
                   metadata={"tier": "gold", "n": 5, "s": "abc"})
        self.m.add("silver fact", user_id="f", infer=False,
                   metadata={"tier": "silver", "n": 1, "s": "xyz"})

    def names(self, filters):
        rows = self.m.get_all(user_id="f", filters=filters)["results"]
        return sorted(r["metadata"]["tier"] for r in rows)

    def test_eq(self):
        self.assertEqual(self.names({"tier": "gold"}), ["gold"])

    def test_ne(self):
        self.assertEqual(self.names({"tier": {"operator": "ne", "value": "gold"}}),
                         ["silver"])

    def test_gt(self):
        self.assertEqual(self.names({"n": {"operator": "gt", "value": 3}}), ["gold"])

    def test_gte(self):
        self.assertEqual(self.names({"n": {"operator": "gte", "value": 5}}), ["gold"])

    def test_lt(self):
        self.assertEqual(self.names({"n": {"operator": "lt", "value": 3}}), ["silver"])

    def test_lte(self):
        self.assertEqual(self.names({"n": {"operator": "lte", "value": 1}}), ["silver"])

    def test_in(self):
        self.assertEqual(self.names({"tier": {"operator": "in",
                                              "value": ["gold", "bronze"]}}),
                         ["gold"])

    def test_nin(self):
        self.assertEqual(self.names({"tier": {"operator": "nin",
                                              "value": ["gold"]}}), ["silver"])

    def test_contains(self):
        self.assertEqual(self.names({"s": {"operator": "contains",
                                           "value": "bc"}}), ["gold"])

    def test_icontains(self):
        self.assertEqual(self.names({"s": {"operator": "icontains",
                                           "value": "XY"}}), ["silver"])

    def test_startswith(self):
        self.assertEqual(self.names({"s": {"operator": "startswith",
                                           "value": "a"}}), ["gold"])

    def test_exists(self):
        self.assertEqual(len(self.names({"n": {"operator": "exists",
                                               "value": True}})), 2)

    def test_exists_missing_key(self):
        self.assertEqual(self.names({"nope": {"operator": "exists",
                                              "value": True}}), [])

    def test_and(self):
        self.assertEqual(self.names({"AND": [{"tier": "gold"},
                                             {"n": {"operator": "gte",
                                                    "value": 5}}]}), ["gold"])

    def test_or(self):
        self.assertEqual(self.names({"OR": [{"tier": "gold"},
                                            {"n": {"operator": "lt",
                                                   "value": 3}}]}),
                         ["gold", "silver"])

    def test_not(self):
        self.assertEqual(self.names({"NOT": {"tier": "gold"}}), ["silver"])

    def test_dollar_and(self):
        self.assertEqual(self.names({"$and": [{"tier": "silver"}]}), ["silver"])

    def test_leaf_key_operator(self):
        self.assertEqual(self.names({"AND": [{"key": "tier", "operator": "eq",
                                              "value": "gold"}]}), ["gold"])

    def test_scope_in_filters(self):
        rows = self.m.get_all(filters={"user_id": "f", "tier": "gold"})["results"]
        self.assertEqual(len(rows), 1)

    def test_unknown_value_no_match(self):
        self.assertEqual(self.names({"tier": "bronze"}), [])

    def test_match_without_filters(self):
        self.assertTrue(self.m._match({"metadata": {}}, None))


# ---------------------------------------------------------------------------
# history
# ---------------------------------------------------------------------------

class TestHistory(Base):
    def test_add_event(self):
        mid = self.seed("I like cricket.")["results"][0]["id"]
        event = self.m.history(mid)[0]
        self.assertEqual(event["event"], "ADD")
        self.assertIsNone(event["old_memory"])

    def test_sequence(self):
        mid = self.seed("I like cricket.")["results"][0]["id"]
        self.m.update(mid, "Alice likes hockey")
        self.m.delete(mid)
        self.assertEqual([h["event"] for h in self.m.history(mid)],
                         ["ADD", "UPDATE", "DELETE"])

    def test_missing_id_empty(self):
        self.assertEqual(self.m.history("nope"), [])

    def test_event_fields(self):
        mid = self.seed("I like cricket.")["results"][0]["id"]
        event = self.m.history(mid)[0]
        for key in ("id", "memory_id", "event", "created_at", "actor_id", "role"):
            self.assertIn(key, event)

    def test_history_cap(self):
        old = M.MAX_HISTORY
        M.MAX_HISTORY = 3
        try:
            mid = self.seed("I like cricket.")["results"][0]["id"]
            for i in range(5):
                self.m.update(mid, "Alice likes hockey %d" % i)
            self.assertEqual(len(self.m.history(mid)), 3)
        finally:
            M.MAX_HISTORY = old

    def test_actor_recorded(self):
        mid = self.seed("I like cricket.")["results"][0]["id"]
        self.assertEqual(self.m.history(mid)[0]["actor_id"], "alice")


# ---------------------------------------------------------------------------
# graph memory
# ---------------------------------------------------------------------------

class TestGraph(Base):
    def test_graph_enabled(self):
        self.assertIsNotNone(self.m.graph)

    def test_graph_disabled(self):
        m = M.Memory(M.MemoryConfig(collection="nog"),
                     state_path=Path(tempfile.mkdtemp()) / "s.json")
        self.assertIsNone(m.graph)

    def test_triple_after_add(self):
        self.seed("I work at Acme.")
        rels = [t["relation"] for t in self.m.graph.triples()]
        self.assertIn("works_at", rels)

    def test_triple_source_target(self):
        self.seed("I work at Acme.")
        t = self.m.graph.triples()[0]
        self.assertEqual(t["source"], "alice")
        self.assertEqual(t["target"], "acme")

    def test_triples_for_direct(self):
        rows = M.MemoryGraph.triples_for("Alice lives in Karachi")
        self.assertIn(("alice", "lives_in", "karachi"), rows)

    def test_graph_search(self):
        self.seed("I work at Acme.")
        rows = self.m.graph.search("acme")
        self.assertTrue(rows)
        self.assertIn("score", rows[0])

    def test_graph_neighbors(self):
        self.seed("I work at Acme.")
        self.assertTrue(self.m.graph.neighbors("acme"))

    def test_graph_summary(self):
        self.seed("I work at Acme.")
        summary = self.m.graph.summary()
        self.assertGreaterEqual(summary["entities"], 2)
        self.assertGreaterEqual(summary["relations"], 1)

    def test_graph_removed_on_delete(self):
        mid = self.seed("I work at Acme.")["results"][0]["id"]
        self.m.delete(mid)
        self.assertEqual([t for t in self.m.graph.triples()
                          if t["memory_id"] == mid], [])

    def test_graph_clear(self):
        self.seed("I work at Acme.")
        self.m.graph.clear()
        self.assertEqual(self.m.graph.triples(), [])

    def test_entity_cap(self):
        text = " ".join("Name%d" % i for i in range(40))
        self.assertLessEqual(len(M.MemoryGraph._entities(text)), 12)


# ---------------------------------------------------------------------------
# persistence
# ---------------------------------------------------------------------------

class TestPersistence(Base):
    def test_state_file_created(self):
        self.assertTrue(self.m.path.exists())

    def test_reload_sees_memory(self):
        self.seed("I like cricket.")
        again = M.Memory(M.MemoryConfig(collection="base"),
                         state_path=self.m.path)
        self.assertEqual(again.get_all(user_id="alice")["count"], 1)

    def test_no_tmp_left(self):
        self.seed("I like cricket.")
        leftovers = list(self.m.path.parent.glob("*.tmp"))
        self.assertEqual(leftovers, [])

    def test_corrupt_state_recovers(self):
        self.m.path.write_text("{not json", encoding="utf-8")
        self.assertEqual(self.m.get_all(user_id="alice")["count"], 0)

    def test_memory_cap(self):
        old = M.MAX_MEMORIES
        M.MAX_MEMORIES = 5
        try:
            for i in range(8):
                self.m.add("fact number %d" % i, user_id="alice", infer=False)
            self.assertEqual(self.m.get_all(user_id="alice")["count"], 5)
        finally:
            M.MAX_MEMORIES = old


# ---------------------------------------------------------------------------
# MemoryClient
# ---------------------------------------------------------------------------

class TestMemoryClient(Base):
    def setUp(self):
        super().setUp()
        self.c = M.MemoryClient(state_path=self.m.path)

    def test_project(self):
        self.assertEqual(self.c.project, "oktimas")

    def test_add_ignores_version(self):
        res = self.c.add("I like cricket.", user_id="alice", version="v2")
        self.assertTrue(res["results"])

    def test_users(self):
        self.c.add("I like cricket.", user_id="alice")
        self.assertEqual(self.c.users()[0]["user_id"], "alice")

    def test_feedback(self):
        mid = self.c.add("I like cricket.", user_id="alice")["results"][0]["id"]
        self.c.feedback(mid, "NEGATIVE")
        self.assertEqual(self.c.get(mid)["metadata"]["feedback"], "NEGATIVE")

    def test_feedback_missing_raises(self):
        with self.assertRaises(M.Mem0Error):
            self.c.feedback("nope")

    def test_delete_users(self):
        self.c.add("I like cricket.", user_id="alice")
        self.c.add("I like chess.", user_id="bob")
        out = self.c.delete_users(["alice", "bob"])
        self.assertEqual(out["deleted"], 2)


# ---------------------------------------------------------------------------
# module API / tool / router
# ---------------------------------------------------------------------------

class TestModuleApi(Base):
    def setUp(self):
        super().setUp()
        M.reset()

    def test_get_memory_cached(self):
        self.assertIs(M.get_memory(), M.get_memory())

    def test_reset_store_cache(self):
        first = M.get_memory()
        M.reset_store_cache()
        self.assertIsNot(first, M.get_memory())

    def test_stats_keys(self):
        st = M.stats()
        for key in ("version", "collection", "module", "features", "source"):
            self.assertIn(key, st)

    def test_check_view(self):
        view = M.check_view()
        self.assertIn("MEM0 LAYER", view)
        self.assertIn(M.VERSION, view)

    def test_audit_tail_after_add(self):
        M.tool_mem0("add", text="I like tea.", user_id="alice")
        self.assertTrue(M.audit_tail(5))

    def test_verify_audit_ok(self):
        M.tool_mem0("add", text="I like tea.", user_id="alice")
        self.assertTrue(M.verify_audit()["ok"])

    def test_reset_clears_module_store(self):
        M.tool_mem0("add", text="I like tea.", user_id="alice")
        M.reset()
        self.assertEqual(M.get_memory().get_all(user_id="alice")["count"], 0)


class TestTool(Base):
    def setUp(self):
        super().setUp()
        M.reset()

    def test_check(self):
        self.assertIn("MEM0 LAYER", M.tool_mem0("check"))

    def test_stats_json(self):
        data = json.loads(M.tool_mem0("stats"))
        self.assertEqual(data["name"] if "name" in data else "Mem0", "Mem0")

    def test_add(self):
        out = M.tool_mem0("add", text="I like cricket.", user_id="alice")
        self.assertIn("ADD", out)

    def test_add_empty(self):
        self.assertIn("❌", M.tool_mem0("add"))

    def test_add_default_user(self):
        M.tool_mem0("add", text="I like cricket.")
        self.assertEqual(M.get_memory().get_all(user_id="hassan")["count"], 1)

    def test_search(self):
        M.tool_mem0("add", text="I like cricket.", user_id="alice")
        self.assertIn("cricket", M.tool_mem0("search", query="cricket",
                                             user_id="alice"))

    def test_search_empty(self):
        self.assertIn("❌", M.tool_mem0("search"))

    def test_search_no_match(self):
        self.assertIn("nahi mila", M.tool_mem0("search", query="zzzz",
                                               user_id="alice"))

    def test_list_json(self):
        M.tool_mem0("add", text="I like cricket.", user_id="alice")
        self.assertEqual(json.loads(M.tool_mem0("list", user_id="alice"))["count"], 1)

    def test_get_missing(self):
        self.assertIn("❌", M.tool_mem0("get", memory_id="nope"))

    def test_update(self):
        out = M.tool_mem0("add", text="I like cricket.", user_id="alice")
        mid = M.get_memory().get_all(user_id="alice")["results"][0]["id"]
        self.assertIn("updated", M.tool_mem0("update", memory_id=mid,
                                             query="Alice likes hockey"))

    def test_update_needs_args(self):
        self.assertIn("❌", M.tool_mem0("update"))

    def test_delete(self):
        M.tool_mem0("add", text="I like cricket.", user_id="alice")
        mid = M.get_memory().get_all(user_id="alice")["results"][0]["id"]
        self.assertIn("deleted", M.tool_mem0("delete", memory_id=mid))

    def test_delete_needs_id(self):
        self.assertIn("❌", M.tool_mem0("delete"))

    def test_delete_all_needs_user(self):
        self.assertIn("❌", M.tool_mem0("delete_all"))

    def test_delete_all(self):
        M.tool_mem0("add", text="I like cricket.", user_id="alice")
        out = json.loads(M.tool_mem0("delete_all", user_id="alice"))
        self.assertEqual(out["deleted"], 1)

    def test_history(self):
        M.tool_mem0("add", text="I like cricket.", user_id="alice")
        mid = M.get_memory().get_all(user_id="alice")["results"][0]["id"]
        self.assertIn("ADD", M.tool_mem0("history", memory_id=mid))

    def test_history_empty(self):
        self.assertIn("khaali", M.tool_mem0("history", memory_id="nope"))

    def test_users(self):
        M.tool_mem0("add", text="I like cricket.", user_id="alice")
        self.assertIn("alice", M.tool_mem0("users"))

    def test_graph(self):
        M.tool_mem0("add", text="I work at Acme.", user_id="alice")
        self.assertIn("works_at", M.tool_mem0("graph", query="acme"))

    def test_config(self):
        data = json.loads(M.tool_mem0("config"))
        self.assertEqual(data["embedder"]["provider"], "hash")

    def test_bench(self):
        self.assertIn("add_ms_per_op", M.tool_mem0("bench", limit=2))

    def test_audit(self):
        M.tool_mem0("add", text="I like cricket.", user_id="alice")
        self.assertIn("mem0", M.tool_mem0("audit", limit=2))

    def test_verify(self):
        self.assertIn("ok", M.tool_mem0("verify"))

    def test_reset(self):
        self.assertIn("reset ok", M.tool_mem0("reset"))

    def test_bad_op(self):
        self.assertIn("❌", M.tool_mem0("nonsense"))

    def test_bad_metadata_ignored(self):
        out = M.tool_mem0("add", text="I like cricket.", user_id="alice",
                          metadata="{bad json")
        self.assertIn("ADD", out)


class TestRouter(Base):
    def setUp(self):
        super().setUp()
        M.reset()

    def test_none_for_other_text(self):
        self.assertIsNone(M.handle_mem0_command("mem add something"))

    def test_check(self):
        self.assertIn("MEM0 LAYER", M.handle_mem0_command("mem0native"))

    def test_check_variant(self):
        self.assertIn("MEM0 LAYER", M.handle_mem0_command("mem0n check"))

    def test_layer_alias(self):
        self.assertIn("MEM0 LAYER", M.handle_mem0_command("mem0_layer status"))

    def test_add(self):
        self.assertIn("ADD", M.handle_mem0_command("mem0native add I like tea."))

    def test_search(self):
        M.handle_mem0_command("mem0native add I like tea.")
        self.assertIn("tea", M.handle_mem0_command("mem0native search tea"))

    def test_list(self):
        M.handle_mem0_command("mem0native add I like tea.")
        self.assertIn("count", M.handle_mem0_command("mem0native list"))

    def test_get(self):
        M.handle_mem0_command("mem0native add I like tea.")
        mid = M.get_memory().get_all(user_id="hassan")["results"][0]["id"]
        self.assertIn("memory", M.handle_mem0_command("mem0native get " + mid))

    def test_update(self):
        M.handle_mem0_command("mem0native add I like tea.")
        mid = M.get_memory().get_all(user_id="hassan")["results"][0]["id"]
        out = M.handle_mem0_command("mem0native update %s :: Hassan likes coffee"
                                    % mid)
        self.assertIn("updated", out)

    def test_delete(self):
        M.handle_mem0_command("mem0native add I like tea.")
        mid = M.get_memory().get_all(user_id="hassan")["results"][0]["id"]
        self.assertIn("deleted", M.handle_mem0_command("mem0native delete " + mid))

    def test_history(self):
        M.handle_mem0_command("mem0native add I like tea.")
        mid = M.get_memory().get_all(user_id="hassan")["results"][0]["id"]
        self.assertIn("ADD", M.handle_mem0_command("mem0native history " + mid))

    def test_users(self):
        M.handle_mem0_command("mem0native add I like tea.")
        self.assertIn("hassan", M.handle_mem0_command("mem0native users"))

    def test_graph(self):
        M.handle_mem0_command("mem0native add I work at Acme.")
        self.assertIn("works_at", M.handle_mem0_command("mem0native graph acme"))

    def test_config(self):
        self.assertIn("embedder", M.handle_mem0_command("mem0native config"))

    def test_stats(self):
        self.assertIn("collection", M.handle_mem0_command("mem0native stats"))

    def test_verify(self):
        self.assertIn("ok", M.handle_mem0_command("mem0native verify"))

    def test_reset(self):
        self.assertIn("reset ok", M.handle_mem0_command("mem0native reset"))

    def test_bad_sub(self):
        self.assertIn("❌", M.handle_mem0_command("mem0native nonsense"))


# ---------------------------------------------------------------------------
# demo / bench
# ---------------------------------------------------------------------------

class TestDemoBench(unittest.TestCase):
    def test_demo_ok(self):
        d = M.demo()
        self.assertTrue(d["ok"], d.get("checks"))

    def test_demo_checks_all_true(self):
        checks = M.demo()["checks"]
        for key, val in checks.items():
            if not key.endswith("error"):
                self.assertTrue(val, key)

    def test_demo_no_error(self):
        self.assertNotIn("demo_error", M.demo()["checks"])

    def test_bench_runs(self):
        out = M.bench(3)
        self.assertEqual(out["runs"], 3)
        self.assertEqual(out["memories"], 3)

    def test_bench_keys(self):
        out = M.bench(2)
        for key in ("add_ms_per_op", "search_ms_per_q", "dim"):
            self.assertIn(key, out)


if __name__ == "__main__":
    unittest.main(verbosity=1)
