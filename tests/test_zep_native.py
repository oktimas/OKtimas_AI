"""Zep native layer tests — Apache-2.0 port (repo #3 upgrade).

Covers the Zep contract: sessions, episodes, temporal facts with
valid_at/invalid_at, contradiction invalidation, dedupe/mentions, rule-based
extraction, entity graph, deterministic summaries, context building, search
scopes (messages/summary/facts), similarity + MMR, persistence, hash-chained
audit, registry tool and router.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

_TMP = tempfile.mkdtemp(prefix="oktimas_zep_native_")
os.environ["OKTIMAS_ZEP_NATIVE_STATE"] = str(Path(_TMP) / "state.json")
os.environ["OKTIMAS_ZEP_AUDIT"] = str(Path(_TMP) / "audit.jsonl")

from brain import zep_native as Z


def new_memory(name="t") -> "Z.Memory":
    path = Path(tempfile.mkdtemp(prefix="oktimas_zep_%s_" % name)) / "state.json"
    return Z.Memory(path=path)


MSGS = [
    {"role": "user", "content": "I work at OKTIMAS as an AI engineer."},
    {"role": "user", "content": "I live in Karachi. I love cricket."},
    {"role": "assistant", "content": "Noted, Hassan."},
    {"role": "user", "content": "My laptop is a Dell XPS 15."},
]


class Base(unittest.TestCase):
    def setUp(self):
        Z.reset_memory()
        self.mem = new_memory(self._testMethodName[:18])
        self.mem.add_session("s1", user_id="hassan")
        self.mem.add_session("s2", user_id="ali")

    def seeded(self):
        self.mem.add("s1", MSGS)
        return self.mem


# ---------------------------------------------------------------------------
# metadata
# ---------------------------------------------------------------------------
class ModuleTests(unittest.TestCase):
    def test_version(self):
        self.assertEqual(Z.VERSION, "1.0.0-oktimas-port")

    def test_license(self):
        self.assertEqual(Z.LICENSE, "Apache-2.0")

    def test_source(self):
        self.assertEqual(Z.SOURCE, "getzep/zep")

    def test_constants(self):
        self.assertEqual((Z.MESSAGES, Z.SUMMARY, Z.FACTS), ("messages", "summary", "facts"))
        self.assertEqual((Z.SIMILARITY, Z.MMR), ("similarity", "mmr"))

    def test_info(self):
        info = Z.zep_native_get_info()
        self.assertEqual(info["name"], "Zep (native)")
        self.assertTrue(info["available"])

    def test_check_view(self):
        self.assertIn("ZEP NATIVE", Z.check_view())

    def test_no_network_imports(self):
        self.assertNotIn("requests", Z.__dict__)
        self.assertNotIn("neo4j", Z.__dict__)


# ---------------------------------------------------------------------------
# embeddings + maths
# ---------------------------------------------------------------------------
class EmbedTests(unittest.TestCase):
    def test_deterministic(self):
        self.assertEqual(Z.embed("hassan likes cricket"), Z.embed("hassan likes cricket"))

    def test_normalised(self):
        vec = Z.embed("hassan likes cricket")
        norm = sum(value * value for value in vec) ** 0.5
        self.assertAlmostEqual(norm, 1.0, places=4)

    def test_dim(self):
        self.assertEqual(len(Z.embed("x", 32)), 32)
        self.assertEqual(len(Z.embed("x")), Z.EMBED_DIM)

    def test_different_text_differs(self):
        self.assertNotEqual(Z.embed("cricket"), Z.embed("football"))

    def test_empty(self):
        self.assertEqual(len(Z.embed("")), Z.EMBED_DIM)

    def test_cosine_identical(self):
        vec = Z.embed("hello world")
        self.assertAlmostEqual(Z.cosine(vec, vec), 1.0, places=4)

    def test_cosine_zero_for_empty(self):
        self.assertEqual(Z.cosine([], [1.0]), 0.0)

    def test_bm25_ranks_matching_doc(self):
        scores = Z.bm25("cricket", [("a", "i love cricket"), ("b", "i love chess")])
        self.assertGreater(scores["a"], 0)
        self.assertNotIn("b", scores)

    def test_bm25_empty(self):
        self.assertEqual(Z.bm25("x", []), {})
        self.assertEqual(Z.bm25("", [("a", "text")]), {})

    def test_mmr_dedupes(self):
        items = [("a", Z.embed("dell laptop"), 0.9),
                 ("b", Z.embed("dell laptop"), 0.89),
                 ("c", Z.embed("weather lahore"), 0.2)]
        picked = Z.mmr_select(items, 2, 0.5)
        self.assertEqual(len(picked), 2)
        self.assertEqual(picked[0][0], "a")

    def test_mmr_limit_zero(self):
        self.assertEqual(Z.mmr_select([("a", Z.embed("x"), 1.0)], 0), [])

    def test_tokens(self):
        self.assertEqual(Z.tokens("Hello, WORLD!"), ["hello", "world"])

    def test_sentences(self):
        self.assertEqual(len(Z.sentences("One. Two! Three?")), 3)


# ---------------------------------------------------------------------------
# extraction
# ---------------------------------------------------------------------------
class ExtractTests(unittest.TestCase):
    def facts(self, text, speaker="hassan"):
        return Z.extract_facts(text, speaker)

    def test_work_at(self):
        found = self.facts("I work at OKTIMAS as an AI engineer.")
        self.assertEqual(found[0]["predicate"], "works_at")
        self.assertEqual(found[0]["object"], "OKTIMAS")

    def test_works_at_third_person(self):
        found = self.facts("Ali works at Netsol.")
        self.assertEqual(found[0]["subject"], "Ali")
        self.assertEqual(found[0]["predicate"], "works_at")

    def test_lives_in(self):
        found = self.facts("I live in Karachi now.")
        self.assertEqual(found[0]["object"], "Karachi")

    def test_loves(self):
        found = self.facts("I love cricket.")
        self.assertEqual(found[0]["predicate"], "likes")

    def test_possessive_subject(self):
        found = self.facts("My laptop is a Dell XPS 15.")
        self.assertEqual(found[0]["subject"], "hassan's laptop")
        self.assertEqual(found[0]["object"], "Dell XPS 15")

    def test_filler_prefix_stripped(self):
        found = self.facts("Actually I live in Lahore.")
        self.assertEqual(found[0]["subject"], "hassan")

    def test_pronoun_he_maps_to_speaker(self):
        found = self.facts("He lives in Multan.")
        self.assertEqual(found[0]["subject"], "hassan")

    def test_conjunction_cut(self):
        found = self.facts("I live in Quetta and work remote.")
        self.assertEqual(found[0]["object"], "Quetta")

    def test_no_relation_yields_nothing(self):
        self.assertEqual(self.facts("thanks for the help"), [])

    def test_empty_text(self):
        self.assertEqual(self.facts(""), [])

    def test_multiple_sentences(self):
        found = self.facts("I live in Karachi. I love cricket.")
        self.assertEqual(len(found), 2)

    def test_dedupes_same_sentence(self):
        found = self.facts("I love cricket and I love cricket.")
        self.assertEqual(len(found), 1)

    def test_bought(self):
        found = self.facts("I bought a Dell XPS 15.")
        self.assertEqual(found[0]["predicate"], "bought")
        self.assertEqual(found[0]["object"], "Dell XPS 15")

    def test_object_strips_article(self):
        found = self.facts("I own the shop.")
        self.assertEqual(found[0]["object"], "shop")

    def test_is_pattern(self):
        found = self.facts("Sara is a doctor.")
        self.assertEqual(found[0]["predicate"], "is")
        self.assertEqual(found[0]["object"], "doctor")

    def test_relation_mid_word_ignored(self):
        found = self.facts("This island is paradise.")
        self.assertTrue(all("island is" not in fact["fact"] for fact in found))

    def test_custom_extractor_injected(self):
        mem = new_memory("extractor")
        mem.extractor = lambda text, speaker: [{"subject": speaker,
                                               "predicate": "said",
                                               "object": text[:20],
                                               "fact": "custom fact"}]
        mem.add_session("x")
        result = mem.add("x", [{"role": "user", "content": "anything"}])
        self.assertEqual(result["facts"][0]["fact"], "custom fact")

    def test_bad_extractor_swallowed(self):
        mem = new_memory("badextractor")
        mem.extractor = lambda text, speaker: 1 / 0
        mem.add_session("x")
        self.assertEqual(mem.add("x", [{"role": "user",
                                        "content": "I love cricket"}])["facts"], [])

    def test_clause_subject_not_glued(self):
        found = self.facts(
            "Main OKTIMAS bana raha hoon aur Python 3.15 use karta hoon.")
        self.assertTrue(any(f["subject"] == "Python 3.15" for f in found),
                        found)

    def test_llm_facts_are_not_mixed_with_rule_facts(self):
        mem = new_memory("llmonly")
        mem.extractor = lambda text, speaker: [{"subject": "hassan",
                                                "predicate": "likes",
                                                "object": "chai",
                                                "fact": "hassan likes chai"}]
        mem.add_session("x")
        result = mem.add("x", [{"role": "user",
                                 "content": "I love cricket and I live in Karachi."}])
        self.assertEqual([fact["fact"] for fact in result["facts"]],
                         ["hassan likes chai"])


# ---------------------------------------------------------------------------
# sessions + episodes
# ---------------------------------------------------------------------------
class SessionTests(Base):
    def test_created(self):
        self.assertEqual(self.mem.get_session("s1")["user_id"], "hassan")

    def test_list(self):
        self.assertEqual([row["session_id"] for row in self.mem.list_sessions()],
                         ["s1", "s2"])

    def test_add_session_idempotent(self):
        self.mem.add_session("s1", metadata={"topic": "work"})
        self.assertEqual(self.mem.get_session("s1")["metadata"]["topic"], "work")

    def test_missing_session_raises(self):
        with self.assertRaises(Z.SessionNotFoundError):
            self.mem.get_session("ghost")

    def test_empty_name_raises(self):
        with self.assertRaises(Z.ZepError):
            self.mem.add_session("")

    def test_add_message(self):
        result = self.mem.add("s1", [{"role": "user", "content": "I love cricket."}])
        self.assertEqual(len(result["messages"]), 1)
        self.assertEqual(result["messages"][0]["id"], 1)

    def test_add_single_dict(self):
        self.mem.add("s1", {"role": "user", "content": "I love cricket."})
        self.assertEqual(len(self.mem.get("s1")), 1)

    def test_message_ids_increment(self):
        self.mem.add("s1", [{"role": "user", "content": "one"},
                            {"role": "user", "content": "two"}])
        self.mem.add("s1", [{"role": "user", "content": "three"}])
        self.assertEqual([row["id"] for row in self.mem.get("s1")], [1, 2, 3])

    def test_add_needs_content(self):
        with self.assertRaises(Z.ZepError):
            self.mem.add("s1", [{"role": "user", "content": "  "}])

    def test_add_empty_list(self):
        with self.assertRaises(Z.ZepError):
            self.mem.add("s1", [])

    def test_lastn(self):
        self.seeded()
        self.assertEqual(len(self.mem.get("s1", lastn=2)), 2)

    def test_since(self):
        self.seeded()
        last = self.mem.get("s1")[-1]["created_at"]
        self.assertTrue(len(self.mem.get("s1", since=last)) >= 1)

    def test_roles_preserved(self):
        self.seeded()
        roles = [row["role"] for row in self.mem.get("s1")]
        self.assertEqual(roles, ["user", "user", "assistant", "user"])

    def test_speaker_uses_name(self):
        self.mem.add("s1", [{"role": "user", "name": "Hassan",
                             "content": "I love cricket."}])
        self.assertEqual(self.mem.get_facts("s1")[0]["subject"], "Hassan")

    def test_return_context(self):
        result = self.mem.add("s1", [{"role": "user", "content": "I love cricket."}],
                              return_context=True)
        self.assertIn("FACTS:", result["context"])

    def test_delete_session(self):
        self.assertTrue(self.mem.delete_session("s2"))
        self.assertFalse(self.mem.delete_session("s2"))
        self.assertEqual(len(self.mem.list_sessions()), 1)

    def test_session_counts(self):
        self.seeded()
        info = self.mem.get_session("s1")
        self.assertEqual(info["message_count"], 4)
        self.assertTrue(info["fact_count"] >= 3)


# ---------------------------------------------------------------------------
# temporal facts
# ---------------------------------------------------------------------------
class FactTests(Base):
    def test_facts_extracted(self):
        self.seeded()
        facts = self.mem.get_facts("s1")
        self.assertTrue(any("OKTIMAS" in fact["fact"] for fact in facts))

    def test_valid_by_default(self):
        self.seeded()
        for fact in self.mem.get_facts("s1"):
            self.assertTrue(fact["valid"])
            self.assertIsNone(fact["invalid_at"])

    def test_contradiction_invalidates_old(self):
        self.seeded()
        self.mem.add("s1", [{"role": "user", "content": "I live in Lahore."}])
        invalid = [fact for fact in self.mem.get_facts("s1", valid_only=False)
                   if not fact["valid"]]
        self.assertTrue(any("Karachi" in fact["object"] for fact in invalid))

    def test_contradiction_keeps_history(self):
        self.seeded()
        self.mem.add("s1", [{"role": "user", "content": "I live in Lahore."}])
        all_facts = self.mem.get_facts("s1", valid_only=False)
        self.assertTrue(any("Karachi" in fact["object"] for fact in all_facts))
        self.assertTrue(any("Lahore" in fact["object"] for fact in all_facts))

    def test_new_fact_is_valid(self):
        self.seeded()
        self.mem.add("s1", [{"role": "user", "content": "I live in Lahore."}])
        objects = [fact["object"] for fact in self.mem.get_facts("s1")]
        self.assertIn("Lahore", objects)
        self.assertNotIn("Karachi", objects)

    def test_invalidation_timestamp_set(self):
        self.seeded()
        self.mem.add("s1", [{"role": "user", "content": "I live in Lahore."}])
        invalid = [fact for fact in self.mem.get_facts("s1", valid_only=False)
                   if not fact["valid"]]
        self.assertTrue(invalid[0]["invalid_at"])
        self.assertTrue(invalid[0]["expired_at"])

    def test_dedupe_bumps_mentions(self):
        self.mem.add("s1", [{"role": "user", "content": "I love cricket."}])
        self.mem.add("s1", [{"role": "user", "content": "I love cricket."}])
        facts = self.mem.get_facts("s1")
        self.assertEqual(len(facts), 1)
        self.assertEqual(facts[0]["mentions"], 2)

    def test_dedupe_keeps_one_episode_per_message(self):
        self.mem.add("s1", [{"role": "user", "content": "I love cricket."}])
        self.mem.add("s1", [{"role": "user", "content": "I love cricket."}])
        self.assertEqual(len(self.mem.get_facts("s1")[0]["episodes"]), 2)

    def test_mentions_one_for_new(self):
        self.mem.add("s1", [{"role": "user", "content": "I love cricket."}])
        self.assertEqual(self.mem.get_facts("s1")[0]["mentions"], 1)

    def test_add_fact_manual(self):
        record = self.mem.add_fact("s1", subject="hassan", predicate="likes",
                                   object="tea")
        self.assertTrue(record["valid"])
        self.assertEqual(record["object"], "tea")

    def test_add_fact_needs_subject_object(self):
        with self.assertRaises(Z.ZepError):
            self.mem.add_fact("s1", subject="", object="")

    def test_add_fact_invalidates_same_predicate(self):
        self.mem.add_fact("s1", subject="hassan", predicate="likes", object="tea")
        result = self.mem.add_fact("s1", subject="hassan", predicate="likes",
                                   object="coffee")
        self.assertEqual(len(result["invalidated"]), 1)

    def test_add_fact_metadata(self):
        record = self.mem.add_fact("s1", subject="a", predicate="is", object="b",
                                   metadata={"source": "test"})
        self.assertEqual(record["uuid"] in self.mem._load()["sessions"]["s1"]["facts"],
                         True)

    def test_invalidate_fact(self):
        record = self.mem.add_fact("s1", subject="a", predicate="is", object="b")
        out = self.mem.invalidate_fact("s1", record["uuid"])
        self.assertFalse(out["valid"])
        self.assertEqual(self.mem.get_facts("s1"), [])

    def test_invalidate_unknown_raises(self):
        with self.assertRaises(Z.FactNotFoundError):
            self.mem.invalidate_fact("s1", "nope")

    def test_get_facts_limit(self):
        self.seeded()
        self.assertEqual(len(self.mem.get_facts("s1", limit=1)), 1)

    def test_get_facts_order_recent(self):
        self.seeded()
        facts = self.mem.get_facts("s1", order="recent")
        self.assertTrue(facts)

    def test_get_facts_order_mentions(self):
        self.mem.add("s1", [{"role": "user", "content": "I love cricket."}])
        self.mem.add("s1", [{"role": "user", "content": "I love cricket."}])
        facts = self.mem.get_facts("s1", order="mentions")
        self.assertEqual(facts[0]["mentions"], 2)

    def test_get_facts_subject_filter(self):
        self.seeded()
        facts = self.mem.get_facts("s1", subject="hassan")
        self.assertTrue(facts)
        self.assertTrue(all(fact["subject"] == "hassan" for fact in facts))

    def test_timeline_ordered(self):
        self.seeded()
        events = self.mem.timeline("s1")
        stamps = [event["at"] for event in events]
        self.assertEqual(stamps, sorted(stamps))

    def test_timeline_contains_invalid_events(self):
        self.seeded()
        self.mem.add("s1", [{"role": "user", "content": "I live in Lahore."}])
        kinds = {event["kind"] for event in self.mem.timeline("s1")}
        self.assertIn("fact_invalid", kinds)


# ---------------------------------------------------------------------------
# graph
# ---------------------------------------------------------------------------
class GraphTests(Base):
    def test_nodes_created(self):
        self.seeded()
        names = [node["name"] for node in self.mem.get_nodes("s1")]
        self.assertTrue(any("hassan" in name.casefold() for name in names))

    def test_edges_created(self):
        self.seeded()
        self.assertTrue(self.mem.get_edges("s1"))

    def test_edge_weights_increase(self):
        self.mem.add("s1", [{"role": "user", "content": "I love cricket."}])
        self.mem.add("s1", [{"role": "user", "content": "I love cricket."}])
        weights = [edge["weight"] for edge in self.mem.get_edges("s1")]
        self.assertIn(2.0, weights)

    def test_node_mentions(self):
        self.seeded()
        self.assertTrue(all(node["mentions"] >= 1
                            for node in self.mem.get_nodes("s1")))

    def test_graph_shape(self):
        self.seeded()
        graph = self.mem.graph("s1")
        self.assertEqual(set(graph), {"nodes", "edges"})

    def test_edge_endpoints_named(self):
        self.seeded()
        for edge in self.mem.get_edges("s1"):
            self.assertNotIn("uuid", edge["source"])

    def test_sessions_isolated(self):
        self.mem.add("s2", [{"role": "user", "content": "I love chess."}])
        self.assertEqual(self.mem.get_nodes("s1"), [])


# ---------------------------------------------------------------------------
# search
# ---------------------------------------------------------------------------
class SearchTests(Base):
    def test_message_search(self):
        self.seeded()
        found = self.mem.search("s1", "where does Hassan live")
        self.assertTrue(found["hits"])
        self.assertTrue(all(hit["kind"] == "message" for hit in found["hits"]))

    def test_search_relevance_first(self):
        self.seeded()
        found = self.mem.search("s1", "dell xps laptop", limit=3)
        self.assertIn("Dell", found["hits"][0]["content"])

    def test_search_limit(self):
        self.seeded()
        self.assertEqual(len(self.mem.search("s1", "hassan", limit=2)["hits"]), 2)

    def test_search_facts_scope(self):
        self.seeded()
        found = self.mem.search("s1", "OKTIMAS", search_scope=Z.FACTS)
        self.assertTrue(all(hit["kind"] == "fact" for hit in found["hits"]))

    def test_search_facts_excludes_invalid(self):
        self.seeded()
        self.mem.add("s1", [{"role": "user", "content": "I live in Lahore."}])
        found = self.mem.search("s1", "Karachi", search_scope=Z.FACTS)
        self.assertFalse(any("Karachi" in hit["fact"] for hit in found["hits"]))

    def test_search_summary_scope_empty(self):
        self.seeded()
        found = self.mem.search("s1", "hassan", search_scope=Z.SUMMARY)
        self.assertEqual(found["hits"], [])

    def test_search_summary_after_build(self):
        self.seeded()
        self.mem.build_summary("s1")
        found = self.mem.search("s1", "hassan", search_scope=Z.SUMMARY)
        self.assertEqual(found["hits"][0]["kind"], "summary")

    def test_multi_scope(self):
        self.seeded()
        found = self.mem.search("s1", "cricket", search_scope=[Z.MESSAGES, Z.FACTS])
        self.assertTrue(found["hits"])

    def test_mmr(self):
        self.seeded()
        found = self.mem.search("s1", "hassan laptop", search_type=Z.MMR, limit=2)
        self.assertEqual(len(found["hits"]), 2)

    def test_search_needs_query(self):
        with self.assertRaises(Z.ZepError):
            self.mem.search("s1", "  ")

    def test_unknown_scope_raises(self):
        self.seeded()
        with self.assertRaises(Z.ZepError):
            self.mem.search("s1", "x", search_scope="telepathy")

    def test_include_facts(self):
        self.seeded()
        found = self.mem.search("s1", "cricket", include_facts=True)
        self.assertIn("facts", found)

    def test_scores_descending(self):
        self.seeded()
        scores = [hit["score"] for hit in self.mem.search("s1", "hassan", limit=4)["hits"]]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_search_empty_session(self):
        self.assertEqual(self.mem.search("s2", "x")["hits"], [])


# ---------------------------------------------------------------------------
# summary + context
# ---------------------------------------------------------------------------
class SummaryTests(Base):
    def test_summary_content(self):
        self.seeded()
        summary = self.mem.build_summary("s1")
        self.assertTrue(summary["content"])
        self.assertEqual(summary["message_count"], 4)

    def test_summary_deterministic(self):
        self.seeded()
        first = self.mem.build_summary("s1")["content"]
        second = self.mem.build_summary("s1")["content"]
        self.assertEqual(first, second)

    def test_summary_includes_facts(self):
        self.seeded()
        self.assertIn("Facts:", self.mem.build_summary("s1")["content"])

    def test_summary_cached(self):
        self.seeded()
        first = self.mem.summary("s1")
        second = self.mem.summary("s1")
        self.assertEqual(first["content"], second["content"])

    def test_summary_rebuild_after_add(self):
        self.seeded()
        self.mem.summary("s1")
        self.mem.add("s1", [{"role": "user", "content": "I also like tea."}])
        self.assertEqual(self.mem.summary("s1")["message_count"], 5)

    def test_summary_empty_session(self):
        self.assertEqual(self.mem.build_summary("s2")["content"], "")

    def test_context_sections(self):
        self.seeded()
        context = self.mem.build_context("s1")
        self.assertIn("FACTS:", context)
        self.assertIn("RECENT:", context)

    def test_context_empty(self):
        self.assertEqual(self.mem.build_context("s2"), "")

    def test_context_limits_facts(self):
        self.seeded()
        lines = [line for line in self.mem.build_context("s1").splitlines()
                 if line.startswith("- ")]
        self.assertLessEqual(len(lines), 10)


# ---------------------------------------------------------------------------
# persistence + audit
# ---------------------------------------------------------------------------
class PersistenceTests(Base):
    def test_reload_messages(self):
        self.seeded()
        other = Z.Memory(path=self.mem.path)
        self.assertEqual(len(other.get("s1")), 4)

    def test_reload_facts(self):
        self.seeded()
        other = Z.Memory(path=self.mem.path)
        self.assertEqual(len(other.get_facts("s1")), len(self.mem.get_facts("s1")))

    def test_reload_graph(self):
        self.seeded()
        other = Z.Memory(path=self.mem.path)
        self.assertEqual(len(other.get_nodes("s1")), len(self.mem.get_nodes("s1")))

    def test_corrupt_recovers(self):
        self.mem.path.write_text("{nope", encoding="utf-8")
        self.assertEqual(Z.Memory(path=self.mem.path).list_sessions(), [])

    def test_atomic_state_json(self):
        self.seeded()
        json.loads(self.mem.path.read_text(encoding="utf-8"))

    def test_audit_ok(self):
        self.seeded()
        self.assertTrue(Z.verify_audit()["ok"])

    def test_audit_ops(self):
        self.seeded()
        ops = {row["op"] for row in Z.audit_tail(50)}
        self.assertIn("add", ops)

    def test_reset(self):
        self.seeded()
        self.mem.reset()
        self.assertEqual(self.mem.list_sessions(), [])


# ---------------------------------------------------------------------------
# tool + router
# ---------------------------------------------------------------------------
class ToolTests(unittest.TestCase):
    def setUp(self):
        Z.reset_memory()
        Z.get_memory().reset()

    def test_check(self):
        self.assertIn("ZEP NATIVE", Z.tool_zep_native("check"))

    def test_bad_op(self):
        self.assertTrue(Z.tool_zep_native("teleport").startswith("❌"))

    def test_new_and_say(self):
        Z.tool_zep_native("new", session="c1", user_id="hassan")
        out = json.loads(Z.tool_zep_native("say", session="c1",
                                           text="I love cricket."))
        self.assertEqual(out["messages"], 1)
        self.assertTrue(out["facts"])

    def test_say_needs_text(self):
        Z.tool_zep_native("new", session="c2")
        self.assertIn("❌", Z.tool_zep_native("say", session="c2"))

    def test_facts_tool(self):
        Z.tool_zep_native("new", session="c3")
        Z.tool_zep_native("say", session="c3", text="I live in Karachi.")
        self.assertIn("Karachi", Z.tool_zep_native("facts", session="c3"))

    def test_search_tool(self):
        Z.tool_zep_native("new", session="c4")
        Z.tool_zep_native("say", session="c4", text="I love cricket.")
        self.assertIn("hits", Z.tool_zep_native("search", session="c4",
                                                query="cricket"))

    def test_search_tool_needs_query(self):
        Z.tool_zep_native("new", session="c5")
        self.assertIn("❌", Z.tool_zep_native("search", session="c5"))

    def test_graph_tool(self):
        Z.tool_zep_native("new", session="c6")
        Z.tool_zep_native("say", session="c6", text="I love cricket.")
        self.assertIn("nodes", Z.tool_zep_native("graph", session="c6"))

    def test_summary_tool(self):
        Z.tool_zep_native("new", session="c7")
        Z.tool_zep_native("say", session="c7", text="I love cricket.")
        self.assertIn("content", Z.tool_zep_native("summary", session="c7"))

    def test_add_fact_tool(self):
        Z.tool_zep_native("new", session="c8")
        out = Z.tool_zep_native("add_fact", session="c8", subject="hassan",
                                predicate="likes", object="tea")
        self.assertIn('"tea"', out)

    def test_invalidate_tool_needs_uuid(self):
        self.assertIn("❌", Z.tool_zep_native("invalidate", session="c9"))

    def test_delete_tool(self):
        Z.tool_zep_native("new", session="c10")
        self.assertIn("✅", Z.tool_zep_native("delete", session="c10"))

    def test_demo_tool(self):
        self.assertIn("checks", Z.tool_zep_native("demo"))

    def test_verify_tool(self):
        self.assertTrue(json.loads(Z.tool_zep_native("verify"))["ok"])

    def test_stats_tool(self):
        self.assertIn("sessions", json.loads(Z.tool_zep_native("stats")))

    def test_router_none(self):
        self.assertIsNone(Z.handle_zep_native_command("hello"))

    def test_router_check(self):
        self.assertIn("ZEP NATIVE", Z.handle_zep_native_command("zepnative"))

    def test_router_flow(self):
        Z.handle_zep_native_command("zep_native new chat1 hassan")
        out = Z.handle_zep_native_command("zep_layer say chat1 I love cricket.")
        self.assertIn("stored", out)
        self.assertIn("cricket", Z.handle_zep_native_command(
            "zep_layer facts chat1"))
        self.assertIn("cricket", Z.handle_zep_native_command(
            "zepn search chat1 cricket"))
        self.assertIn("nodes", Z.handle_zep_native_command("zepn graph chat1"))

    def test_router_get(self):
        Z.handle_zep_native_command("zepnative new r1")
        Z.handle_zep_native_command("zepnative say r1 hello there")
        self.assertIn("hello there", Z.handle_zep_native_command("zepnative get r1"))

    def test_router_summary(self):
        Z.handle_zep_native_command("zepnative new r2")
        Z.handle_zep_native_command("zepnative say r2 I love cricket.")
        self.assertIn("📝", Z.handle_zep_native_command("zepnative summary r2"))

    def test_router_timeline(self):
        Z.handle_zep_native_command("zepnative new r3")
        Z.handle_zep_native_command("zepnative say r3 I love cricket.")
        self.assertIn("fact_valid", Z.handle_zep_native_command(
            "zepnative timeline r3"))

    def test_router_sessions(self):
        Z.handle_zep_native_command("zepnative new r4")
        self.assertIn("r4", Z.handle_zep_native_command("zepnative sessions"))

    def test_router_unknown(self):
        self.assertIn("commands:", Z.handle_zep_native_command(
            "zepnative teleport"))


# ---------------------------------------------------------------------------
# demo / bench
# ---------------------------------------------------------------------------
class DemoBenchTests(unittest.TestCase):
    def test_demo_all(self):
        text = Z.demo()
        self.assertIn("32/32", text)
        self.assertNotIn("❌", text)

    def test_bench_keys(self):
        payload = Z.bench(20, 2)
        for key in ("messages", "add_ms_per_message", "search_ms", "state_mb"):
            self.assertIn(key, payload)


if __name__ == "__main__":
    unittest.main(verbosity=2)
