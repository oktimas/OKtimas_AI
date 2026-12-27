"""Tests for brain/graphrag_layer.py (#33 native port)."""
import json
import os
import tempfile
import threading
import unittest
from pathlib import Path

_TMP = tempfile.mkdtemp(prefix="graphrag_")
os.environ["OKTIMAS_GRAPHRAG_GRAPH"] = os.path.join(_TMP, "graph.json")
os.environ["OKTIMAS_GRAPHRAG_STATE"] = os.path.join(_TMP, "state.json")
os.environ["OKTIMAS_GRAPHRAG_AUDIT"] = os.path.join(_TMP, "audit.jsonl")

from brain import graphrag_layer as G  # noqa: E402

DOCS = [
    "OKTIMAS is an AI agent built by Hassan Ali. OKTIMAS uses Docker for "
    "sandboxed tools. Hassan Ali founded OKTIMAS in Lahore.",
    "Docker is a container runtime. Docker depends on the Linux kernel. "
    "Postgres is a database used by OKTIMAS.",
    "Redis is an in-memory cache. OKTIMAS uses Redis for caching. "
    "The memory layer integrates with Postgres and Redis.",
]


def build_graph():
    g = G.GraphRAG()
    g.ingest(DOCS, chunk_size=240, overlap=40)
    g.detect_communities(levels=2)
    return g


class TestChunking(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(G.chunk_text(""), [])

    def test_single_sentence(self):
        chunks = G.chunk_text("Short text.", size=200)
        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0]["text"], "Short text.")

    def test_ids_sequential(self):
        chunks = G.chunk_text(" ".join(["Sentence here."] * 40), size=120)
        self.assertEqual([c["id"] for c in chunks],
                         [f"ch_{i:04d}" for i in range(len(chunks))])

    def test_respects_size(self):
        chunks = G.chunk_text(" ".join(["Alpha beta gamma delta."] * 60), size=160)
        self.assertTrue(all(c["n"] <= 200 for c in chunks))

    def test_overlap_repeats_text(self):
        text = " ".join(f"Sentence number {i} is here." for i in range(30))
        chunks = G.chunk_text(text, size=120, overlap=60)
        self.assertGreaterEqual(len(chunks), 2)
        self.assertLess(chunks[1]["start"], chunks[0]["end"])

    def test_long_sentence_hard_split(self):
        chunks = G.chunk_text("x" * 900, size=200, overlap=120)
        self.assertTrue(all(c["n"] <= 200 + 120 for c in chunks))

    def test_positions_monotonic(self):
        chunks = G.chunk_text(" ".join(["A sentence here."] * 20), size=100)
        starts = [c["start"] for c in chunks]
        self.assertEqual(starts, sorted(starts))


class TestExtraction(unittest.TestCase):
    def test_proper_noun(self):
        names = [n for n, _, _ in G.extract_entities("Docker builds images.")]
        self.assertIn("Docker", names)

    def test_acronym(self):
        names = [n for n, _, _ in G.extract_entities("The API uses SQL.")]
        self.assertIn("API", names)

    def test_quoted(self):
        names = [n for n, _, _ in G.extract_entities('We call it "Vector Vault" now.')]
        self.assertIn("Vector Vault", names)

    def test_snake_identifier(self):
        names = [n for n, _, _ in G.extract_entities("Call service_layer first.")]
        self.assertIn("service_layer", names)

    def test_stopword_filtered(self):
        names = [n.casefold() for n, _, _ in G.extract_entities("The cat sat.")]
        self.assertNotIn("the", names)

    def test_no_sentence_bleed(self):
        names = [n for n, _, _ in G.extract_entities("Hassan Ali. OKTIMAS ships.")]
        self.assertNotIn("Hassan Ali. OKTIMAS", names)

    def test_type_organization(self):
        self.assertEqual(G.guess_type("Acme Corp"), "ORGANIZATION")

    def test_type_geo(self):
        self.assertEqual(G.guess_type("Lahore City"), "GEO")

    def test_type_identifier(self):
        self.assertEqual(G.guess_type("memory_layer"), "IDENTIFIER")

    def test_relation_is_a(self):
        text = "Docker is a container runtime."
        ents = G.extract_entities(text)
        rels = G.extract_relations(text, ents)
        self.assertTrue(any(r["label"] in ("IS_A", "RELATED_TO") for r in rels))

    def test_relation_uses(self):
        text = "OKTIMAS uses Docker for isolation."
        rels = G.extract_relations(text, G.extract_entities(text))
        self.assertTrue(any(r["label"] == "USES" for r in rels))

    def test_relation_fallback(self):
        text = "Alpha Beta meets Gamma Delta."
        rels = G.extract_relations(text, G.extract_entities(text))
        self.assertTrue(all(r["label"] for r in rels))

    def test_relation_evidence(self):
        text = "OKTIMAS uses Docker."
        rels = G.extract_relations(text, G.extract_entities(text))
        self.assertTrue(rels and rels[0]["evidence"])

    def test_llm_extraction(self):
        def fake_llm(prompt):
            return json.dumps({"entities": [{"name": "Quantum", "type": "CONCEPT"}],
                               "relations": [{"src": "Quantum", "dst": "Quantum2",
                                              "label": "IS_A"}]})
        g = G.GraphRAG()
        g.ingest(["Quantum is a concept."], llm_fn=fake_llm)
        self.assertTrue(any("quantum" in e["name"].casefold()
                            for e in g.entities.values()))

    def test_llm_failure_falls_back(self):
        def bad_llm(prompt):
            return "not json"
        g = G.GraphRAG()
        g.ingest(["Docker uses Linux."], llm_fn=bad_llm)
        self.assertGreaterEqual(len(g.entities), 1)


class TestResolution(unittest.TestCase):
    def test_canon_case(self):
        self.assertEqual(G.canon_key("Docker"), G.canon_key("docker"))

    def test_canon_plural(self):
        self.assertEqual(G.canon_key("posts"), G.canon_key("post"))

    def test_canon_keeps_oktimas(self):
        self.assertEqual(G.canon_key("OKTIMAS"), "oktimas")

    def test_canon_articles(self):
        self.assertEqual(G.canon_key("The Docker"), "docker")

    def test_resolver_merges(self):
        r = G.EntityResolver()
        r.resolve(["Postgres", "postgres", "Postgres"])
        self.assertEqual(r.canonical("Postgres"), r.canonical("postgres"))

    def test_resolver_display_surface(self):
        r = G.EntityResolver()
        r.resolve(["OKTIMAS", "OKTIMAS", "oktimas"])
        self.assertEqual(r.display[r.canonical("OKTIMAS")], "OKTIMAS")

    def test_jaccard(self):
        self.assertAlmostEqual(G._jaccard("a b", "a b"), 1.0)
        self.assertAlmostEqual(G._jaccard("a b", "c d"), 0.0)


class TestGraph(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = build_graph()

    def test_ingest_counts(self):
        self.assertEqual(self.g.docs, 3)
        self.assertGreaterEqual(len(self.g.chunks), 3)

    def test_entities_found(self):
        self.assertGreaterEqual(len(self.g.entities), 6)

    def test_entity_surface_kept(self):
        self.assertTrue(any(e["name"] == "OKTIMAS" for e in self.g.entities.values()))

    def test_relations_found(self):
        self.assertGreaterEqual(len(self.g.relations), 3)

    def test_chunks_have_entity_ids(self):
        self.assertTrue(all("entity_ids" in c for c in self.g.chunks))

    def test_determinism(self):
        other = G.GraphRAG()
        other.ingest(DOCS, chunk_size=240, overlap=40)
        self.assertEqual(sorted(self.g.entities), sorted(other.entities))

    def test_stats_keys(self):
        stats = self.g.stats()
        for key in ("docs", "chunks", "entities", "relations", "communities", "types"):
            self.assertIn(key, stats)

    def test_graph_view(self):
        view = self.g.graph_view()
        self.assertTrue(view["nodes"])
        self.assertTrue(view["edges"])

    def test_neighbors(self):
        self.assertGreaterEqual(len(self.g.neighbors("OKTIMAS")), 1)

    def test_neighbors_unknown(self):
        self.assertEqual(self.g.neighbors("zzzz-nonexistent"), [])

    def test_save_load(self):
        path = os.path.join(_TMP, "roundtrip.json")
        self.g.save(path)
        loaded = G.GraphRAG.load(path)
        self.assertEqual(len(loaded.entities), len(self.g.entities))
        self.assertEqual(len(loaded.communities), len(self.g.communities))
        self.assertTrue(loaded.chunks)

    def test_load_adjacency(self):
        path = os.path.join(_TMP, "roundtrip2.json")
        self.g.save(path)
        loaded = G.GraphRAG.load(path)
        self.assertEqual(loaded.neighbors("OKTIMAS"), self.g.neighbors("OKTIMAS"))


class TestCommunities(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = build_graph()

    def test_levels_present(self):
        self.assertEqual({c["level"] for c in self.g.communities.values()}, {0, 1})

    def test_members_cover_entities(self):
        level0 = {e for c in self.g.communities.values() if c["level"] == 0
                  for e in c["members"]}
        self.assertEqual(level0, set(self.g.entities))

    def test_parent_links(self):
        level1_ids = {c["id"] for c in self.g.communities.values() if c["level"] == 1}
        parents = [c["parent"] for c in self.g.communities.values() if c["level"] == 0]
        self.assertTrue(any(p in level1_ids for p in parents if p))

    def test_titles(self):
        self.assertTrue(all(c["title"] for c in self.g.communities.values()))

    def test_summaries(self):
        self.assertTrue(any(c["summary"] for c in self.g.communities.values()))

    def test_rank_range(self):
        self.assertTrue(all(1 <= c["rank"] <= 10 for c in self.g.communities.values()))

    def test_deterministic_ids(self):
        other = build_graph()
        self.assertEqual(sorted(self.g.communities), sorted(other.communities))

    def test_empty_graph(self):
        empty = G.GraphRAG()
        out = empty.detect_communities()
        self.assertEqual(out["communities"], 0)


class TestSearch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = build_graph()

    def test_local_entities(self):
        out = self.g.local_search("What does OKTIMAS use for caching?")
        self.assertTrue(out["entities"])

    def test_local_answer(self):
        out = self.g.local_search("What does OKTIMAS use for caching?")
        self.assertIn("redis", out["answer"].casefold())

    def test_local_citations_are_chunks(self):
        out = self.g.local_search("Docker")
        ids = {c["id"] for c in self.g.chunks}
        self.assertTrue(set(out["citations"]).issubset(ids))

    def test_global_reports(self):
        out = self.g.global_search("agent memory database")
        self.assertTrue(out["reports"])

    def test_global_citations(self):
        out = self.g.global_search("agent memory database")
        self.assertEqual([r["id"] for r in out["reports"]], out["citations"])

    def test_global_report_fields(self):
        out = self.g.global_search("docker")
        self.assertTrue({"id", "title", "score", "members", "sentence"}
                        .issubset(out["reports"][0]))

    def test_hybrid(self):
        out = self.g.hybrid_search("Docker sandbox")
        self.assertEqual(out["mode"], "hybrid")
        self.assertIn("local", out)
        self.assertIn("global", out)

    def test_empty_graph_queries(self):
        empty = G.GraphRAG()
        self.assertEqual(empty.local_search("docker")["chunks"], [])
        self.assertEqual(empty.global_search("docker")["reports"], [])

    def test_match_entities_exact(self):
        hits = self.g.match_entities("Postgres")
        self.assertTrue(hits and "postgres" in hits[0]["name"].casefold())

    def test_match_entities_alias(self):
        hits = self.g.match_entities("oktimas")
        self.assertTrue(any("oktimas" in h["name"].casefold() for h in hits))


class TestEvaluation(unittest.TestCase):
    def test_keys(self):
        g = build_graph()
        out = G.evaluate_retrieval(g, [{"query": "Which cache?",
                                        "expected_entities": ["Redis"],
                                        "expected_terms": ["redis"]}])
        for key in ("cases", "entity_recall", "answer_hit_rate", "mrr", "detail"):
            self.assertIn(key, out)

    def test_recall_perfect(self):
        g = build_graph()
        out = G.evaluate_retrieval(g, [
            {"query": "Which cache does OKTIMAS use?", "expected_entities": ["Redis"],
             "expected_terms": ["redis"]},
            {"query": "What isolates tools?", "expected_entities": ["Docker"],
             "expected_terms": ["docker"]}])
        self.assertGreaterEqual(out["entity_recall"], 0.5)

    def test_detail_rows(self):
        g = build_graph()
        out = G.evaluate_retrieval(g, [{"query": "Redis", "expected_entities": ["Redis"],
                                        "expected_terms": ["redis"]}])
        self.assertEqual(len(out["detail"]), 1)


class TestStatsAudit(unittest.TestCase):
    def test_stats_view(self):
        self.assertIn("queries", G.stats_view())

    def test_audit_redaction(self):
        G._audit("t", query="secret query text")
        last = G.audit_tail(1)[0]
        self.assertIn("<redacted", last["query"])

    def test_audit_verify_ok(self):
        self.assertTrue(G.audit_verify()["ok"])

    def test_audit_tamper(self):
        G._audit("t2", n=1)
        path = Path(os.environ["OKTIMAS_GRAPHRAG_AUDIT"])
        original = path.read_text(encoding="utf-8")
        lines = original.splitlines()
        rec = json.loads(lines[-1])
        rec["n"] = 42
        lines[-1] = json.dumps(rec)
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        try:
            self.assertFalse(G.audit_verify()["ok"])
        finally:
            path.write_text(original, encoding="utf-8")

    def test_audit_limit(self):
        for i in range(4):
            G._audit("lim", i=i)
        self.assertLessEqual(len(G.audit_tail(2)), 2)


class TestTool(unittest.TestCase):
    def setUp(self):
        G.reset_graph()

    def test_check(self):
        self.assertIn("GRAPHRAG LAYER", G.tool_graphrag("check"))

    def test_ingest(self):
        out = G.tool_graphrag("ingest", text="\n---\n".join(DOCS))
        self.assertIn("✅", out)

    def test_entities(self):
        G.tool_graphrag("ingest", text=DOCS[0])
        self.assertIn("entities", G.tool_graphrag("entities"))

    def test_relations(self):
        G.tool_graphrag("ingest", text=DOCS[0])
        self.assertIn("relations", G.tool_graphrag("relations"))

    def test_communities(self):
        G.tool_graphrag("ingest", text=DOCS[0])
        self.assertIn("communities", G.tool_graphrag("communities"))

    def test_report_needs_id(self):
        self.assertIn("❌", G.tool_graphrag("report", query="nope"))

    def test_report_valid(self):
        G.tool_graphrag("ingest", text=DOCS[0])
        cid = sorted(G.get_graph().communities)[0]
        self.assertIn("title", G.tool_graphrag("report", query=cid))

    def test_neighbors(self):
        G.tool_graphrag("ingest", text=DOCS[0])
        self.assertIn("neighbors", G.tool_graphrag("neighbors", query="OKTIMAS"))

    def test_local(self):
        G.tool_graphrag("ingest", text=DOCS[0])
        self.assertIn("local search", G.tool_graphrag("local", query="docker"))

    def test_global(self):
        G.tool_graphrag("ingest", text=DOCS[0])
        self.assertIn("global search", G.tool_graphrag("global", query="docker"))

    def test_hybrid_search_op(self):
        G.tool_graphrag("ingest", text=DOCS[0])
        self.assertIn("hybrid search", G.tool_graphrag("search", query="docker"))

    def test_search_missing(self):
        self.assertIn("❌", G.tool_graphrag("local"))

    def test_stats(self):
        self.assertIn("entities", G.tool_graphrag("stats"))

    def test_save_load(self):
        G.tool_graphrag("ingest", text=DOCS[0])
        self.assertIn("saved", G.tool_graphrag("save"))
        self.assertIn("loaded", G.tool_graphrag("load"))

    def test_unknown_op(self):
        self.assertIn("❌", G.tool_graphrag("bogus"))

    def test_audit_and_verify(self):
        self.assertIn("📜", G.tool_graphrag("audit"))
        self.assertIn("ok", G.tool_graphrag("verify"))

    def test_reset(self):
        self.assertIn("ok", G.tool_graphrag("reset"))


class TestRouter(unittest.TestCase):
    def test_unrelated(self):
        self.assertIsNone(G.handle_graphrag_command("hello"))

    def test_check(self):
        self.assertIn("GRAPHRAG", G.handle_graphrag_command("graphrag"))

    def test_ingest(self):
        G.reset_graph()
        self.assertIn("✅", G.handle_graphrag_command("graphrag ingest "
                                                      + DOCS[0]))

    def test_local(self):
        self.assertIn("search", G.handle_graphrag_command("graphrag local docker"))

    def test_neighbors(self):
        self.assertIn("neighbors", G.handle_graphrag_command("graphrag neighbors Docker"))

    def test_unknown_sub(self):
        self.assertIn("❌", G.handle_graphrag_command("graphrag nope"))

    def test_info(self):
        info = G.graphrag_get_info()
        self.assertEqual(info["upstream"], "microsoft/graphrag")
        self.assertIn("local_search", info["features"])


class TestDemoAndBench(unittest.TestCase):
    def test_demo_checks(self):
        out = G.demo()
        self.assertTrue(all(out["checks"].values()),
                        [k for k, v in out["checks"].items() if not v])

    def test_demo_eval(self):
        self.assertGreaterEqual(G.demo()["eval"]["entity_recall"], 0.5)

    def test_bench(self):
        out = G.bench(12)
        self.assertEqual(out["docs"], 12)
        for key in ("ingest_ms", "communities_ms", "local_ms", "global_ms"):
            self.assertGreaterEqual(out[key], 0.0)


class TestConcurrency(unittest.TestCase):
    def test_parallel_queries(self):
        g = build_graph()
        errors, results = [], []

        def work(q):
            try:
                results.append(g.hybrid_search(q, k=2)["mode"])
            except Exception as exc:                     # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=work, args=("docker cache",))
                   for _ in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(errors, [])
        self.assertEqual(results, ["hybrid"] * 5)


if __name__ == "__main__":
    unittest.main()
