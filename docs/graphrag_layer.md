# GraphRAG Layer — native knowledge-graph RAG (`brain/graphrag_layer.py`)

Status: **DONE** (54-repo queue, row #33 — pehle `NONE`, ab NATIVE).
License: MIT (microsoft/graphrag, `Copyright (c) Microsoft Corporation.`) —
verbatim `external/graphrag/LICENSE` (1,141 bytes). Stdlib-only, offline,
deterministic, zero API keys.

## Kyun (gap)

`brain/lightrag_layer.py` (#34) aur `graphiti_layer.py` dono **99/96-line JSON
stubs** the — entity list + text search, koi chunking, resolution, community
ya global search nahi. `retrieval/` sirf chunking karta hai. Row #33 `NONE`.

## Pipeline

```
docs ─► chunk (sentence-boundary, overlap)
     ─► extract entities (proper nouns, acronyms, quoted, snake_case, concepts)
        + relations (verb patterns: IS_A/USES/DEPENDS_ON/WORKS_AT/PART_OF/…)
     ─► resolve (canonical key + alias display + token-Jaccard merge)
     ─► graph (nodes with chunks/mentions/degree, weighted edges)
     ─► communities (label propagation + coarsening, L levels)
     ─► reports (title · rank · rating · extractive summary)
     ─► local / global / hybrid search (citations ke saath)
```

**Local search** — do channel entity linking: (a) naam/alias/canon match,
(b) lexical channel (query se match karne wale chunks ke entities). Phir
1-hop expansion + chunk scoring (`0.55·entity + 0.45·coverage`) + sentence
ranking.

**Global search** — har community report ko query terms se score (idf-ish,
`hits/√len` + rank prior) → map: report ka best sentence → reduce: score order
+ citations.

**Hybrid** — local + global merge (DRIFT ka sasta analog).

## API

```python
from brain import graphrag_layer as G

g = G.GraphRAG()
g.ingest(["doc1 text", "doc2 text"], chunk_size=700, overlap=120)
g.detect_communities(levels=2)

g.local_search("What does OKTIMAS use for caching?")   # entities + chunks + answer
g.global_search("agent memory database")               # reports + answer
g.hybrid_search("Docker sandbox")                      # dono
g.neighbors("OKTIMAS")                                 # graph neighbours
g.stats(); g.save(); G.GraphRAG.load()

G.evaluate_retrieval(g, [{"query": "...", "expected_entities": ["Redis"],
                          "expected_terms": ["redis"]}])
# → {"entity_recall":…, "answer_hit_rate":…, "mrr":…, "detail":[…]}
```

**LLM extraction (optional, upstream parity):**
`g.ingest(docs, llm_fn=lambda prompt: json_string)` — JSON entities/relations;
parse fail ho to rule-based heuristics par fall back.

**Tool / command**

```
graphrag check | entities | relations | communities | stats | save | load |
         audit | verify | demo | bench | reset
graphrag ingest <text, docs "\n---\n" se alag>
graphrag local|global|hybrid|search <query>
graphrag neighbors <entity>   |   graphrag report <community-id>
```

Registry tool `graphrag` args: `op, text, query, top_k, mode, path, limit`.
Route: `graphrag|graph_rag|ms_graphrag`.

## Verification (measured, is repo mein)

`tests/test_graphrag_layer.py` — **95/95 OK** (2.24 s): chunking (ids, size,
overlap, hard split, monotonic positions), extraction (proper nouns, acronyms,
quotes, snake_case, lowercase concepts, stopword filter, no sentence bleed,
type rules, IS_A/USES/fallback relations, evidence, `llm_fn` path + fallback),
resolution (canon case/plural/articles, alias merge, display surface,
Jaccard), graph (counts, surface kept, entity_ids, determinism, stats,
view, neighbours, save/load incl. adjacency), communities (levels, member
coverage, parent links, titles, summaries, rank range, deterministic ids,
empty graph), search (local entities/answer/citations, global reports +
fields + citations, hybrid, empty graph, matching), evaluation (keys, recall,
detail), stats/audit (redaction, chain, tamper+restore, limit), tool (18 ops),
router (7), demo, bench, 5-thread concurrency.

`demo()` — **14/14 checks true** (chunks, entities, relations, OKTIMAS surface,
community hierarchy {0,1}, summaries, local entities+answer, global reports +
citations, hybrid both, neighbours, determinism, eval recall).

Demo evaluation: **entity_recall 1.00 · answer_hit_rate 1.00 · MRR 1.00**
(2 cases) · graph: 10 entities / 8 relations / 9 communities.

`bench()`:

| docs | chunks | entities | relations | communities | ingest | communities | local | global |
|---|---|---|---|---|---|---|---|---|
| 60 | 60 | 77 | 73 | 13 | 160 ms | 60 ms | 45.5 ms | 5.6 ms |
| 300 | 300 | 317 | 313 | 13 | 1,281 ms | 193 ms | 313 ms | 8.9 ms |

**Bug jo pakda (chain integrity):** `_audit` `prev` ko lock ke bahar read
kar raha tha → concurrent threads same `prev` likh dete the aur audit chain
toot jati thi (117 entries, break at 11). Fix: prev read + write ek hi critical
section. Wahi race `brain/sentence_transformers_layer.py` mein bhi fix hui.

## Limitations (honest)

- Extraction **rule-based**: implicit relations (jo verb patterns mein nahi
  aate) miss hongi; real LLM extraction ke liye `llm_fn` do.
- Community detection **Leiden nahi** — label propagation + coarsening;
  modularity optimise nahi hoti, is liye community boundaries upstream se
  alag ho sakti hain (lekin deterministic).
- Reports **extractive** (abstractive summaries nahi).
- Global search community reports par chalta hai; report text chhota hai.
- `match_entities` har query par saare entities/chunks scan karta hai —
  `bench(300)` par local search 313 ms; 10k+ chunks par inverted index
  chahiye hoga (abhi nahi).
- Entity types fixed rules; multilingual (Urdu) extraction sirf CAP_SEQ
  par depend karta hai → Urdu text mein entities kam milengi.
- Single-process JSON graph; koi transactional multi-writer nahi.

## Files

- `brain/graphrag_layer.py` — chunker, extractor, resolver, graph, communities,
  reports, local/global/hybrid search, evaluation, stats, audit, tool, router,
  demo, bench
- `tests/test_graphrag_layer.py` — 95 tests
- `external/graphrag/{LICENSE (MIT verbatim), ORIGIN.md}`
- Registry: tool `graphrag`; route `graphrag|graph_rag|ms_graphrag` in
  `brain/master_brain.py`
