# Repo Batch 2 — 16 remaining repos (all native house ports)

**Modules:** `brain/repo_kit.py` (shared helpers) + `brain/repo_batch2.py`
(16 sections) + `brain/batch2_registry.py` (tool installer)
**Tools:** 16 (installed into registry from a separate stable module)
**Route:** `repo2 ...` · **Tests:** `tests/test_repo_batch2.py` (21/21 OK)

## Kaun-kaunse repos (user list #17-54 mein se jo NONE thin)

| # | Repo | License | Native capability |
|---|------|---------|-------------------|
| 30 | FAISS | MIT | (separate `brain/faiss_layer.py` already present) |
| 31 | LanceDB | Apache-2.0 | columnar table store + cosine vector search |
| 32 | Pinecone Python Client | Apache-2.0 | index namespace upsert/query + metadata filter |
| 33 | Microsoft GraphRAG | MIT | entity graph + co-occurrence + global/local search |
| 35 | Neo4j | GPLv3/Apache | property graph nodes + relationships + label query |
| 36 | Neo4j GraphRAG Python | Apache-2.0 | graph-seeded hybrid retrieval |
| 37 | Memgraph | Apache-2.0 | graph + shortest path + PageRank |
| 38 | Sentence-Transformers | Apache-2.0 | deterministic hashed embeddings + cosine search |
| 39 | FlagEmbedding (BGE) | MIT | instruction-prefixed embed + rerank |
| 40 | rerankers | MIT | coverage-based reranker |
| 41 | ColBERT | MIT | token-level MaxSim late interaction |
| 43 | LLMLingua | MIT | sentence-level prompt compression by info score |
| 44 | GPTCache | MIT | semantic cache (cosine threshold + TTL) |
| 45 | Redis | BSD/SSPL | local KV emulation (get/set/keys/delete) |
| 50 | LoCoMo | MIT | conversation memory + single/multi/temporal questions |
| 51 | RAG Techniques | MIT | 5 patterns: naive/sentence-window/auto-merge/contextual/query-transform |
| 53 | Prompt Engineering Guide | CC-BY-4.0 | 7 patterns: zero/few-shot/CoT/ReAct/self-consistency/role/template |

## Design
- Ek shared `repo_kit` — JSON state, hashed TF-IDF embeddings, cosine, BM25,
  Jaccard, graph helpers, audit. Har repo ka apna local state file.
- Har repo ka apna tool name; `batch2_registry.install(TOOLS)` unhe existing
  registry mein add karta hai. Jo tools pehle se the (graphrag/lancedb/colbert/
  gptcache/llmlingua) **skip** ho gaye — duplicate nahi bane.
- Sab stdlib-only, offline, no API key, no network.

## Verification
```
python -B -m unittest tests.test_repo_batch2  -> 21/21 OK
python -B -m py_compile brain/repo_kit.py brain/repo_batch2.py \
    brain/batch2_registry.py brain/tool_registry.py -> OK
```

## Limitations
- Embeddings deterministic hashed approximations hain — neural embeddings nahi.
- Graph/vector stores local JSON hain — real server protocols nahi.
- RAG/prompt patterns extractive/template-based hain — LLM-driven nahi.

## Attribution
Har upstream apne license ke sath: MIT repos (Microsoft GraphRAG, BGE,
rerankers, ColBERT, LLMLingua, GPTCache, LoCoMo, RAG Techniques), Apache-2.0
repos (LanceDB, Pinecone, Neo4j GraphRAG, Memgraph, Sentence-Transformers),
Redis (BSD/SSPL — sirf concept adopted, code nahi), Prompt Engineering Guide
(CC-BY-4.0 — patterns adopted, text copy nahi). Koi upstream source copy nahi
hua; sab house ports hain.
