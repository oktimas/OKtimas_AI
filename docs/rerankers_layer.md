# Rerankers Layer — native reranking + ranking quality (`brain/rerankers_layer.py`)

Status: **DONE** (54-repo queue, row #40 — pehle `NONE`, ab NATIVE).
License: **Apache-2.0** (AnswerDotAI/rerankers, `Copyright 2023 Thiago Laitz`)
— verbatim text `external/rerankers/LICENSE` (downloaded 2026-11-28).
Stdlib-only, offline, deterministic. Zero API keys, zero downloads.

## Kyun (gap)

`retrieval/pipeline.py` retrieval karta tha (BM25 + vector + weighted merge),
par uske baad **koi reranking stage nahi thi**: na cross-encoder scoring, na
late interaction (MaxSim), na rank fusion (RRF), na cascade. Aur quality
measure bhi nahi hoti thi — `brain/ranx_integration.py` sirf reference-mode
adapter hai (pip `ranx` installed nahi), `pytrec_eval` bhi wahi. Yani "ye
ranking behtar hai" kehne ka koi proof nahi tha. Ab dono cheezein hain:
rerankers + native nDCG/MRR/MAP.

## Rankers (8)

| Ranker | Kya karta hai | Kab |
|---|---|---|
| `bm25` | Okapi BM25 (k1=1.5, b=0.75), true df/idf/avgdl | keyword baseline, fast |
| `tfidf` | sublinear tf + smoothed idf + cosine | normalized similarity |
| `overlap` | idf-weighted query coverage + exact-phrase bonus | cheapest shortlist |
| `cross` | joint features: coverage, bigram match, **term proximity** (min span), density | cross-encoder *shape*, offline |
| `colbert` | late interaction **MaxSim** over hashed token vectors | quality-first (slow) |
| `rrf` | reciprocal rank fusion `Σ w/(k+rank)` | merging any two lists |
| `cascade` | cheap stage → precise stage on survivors | scale |
| `listwise` | RankGPT-style sliding window + Borda, `llm_fn` injectable | LLM/prompt rerank |

Har ranker ek hi contract deta hai: `rank(query, docs, top_k)` →
`[{"id","score"}]`, ties `id` par stable (reproducible).

## Pipeline (explainable)

```python
from brain import rerankers_layer as RR

pipe = RR.RerankPipeline(
    stages=[(RR.OverlapRanker(), 50), (RR.CrossFeatureRanker(), 20)],
    top_k=5, normalize="minmax", min_score=0.1)
out = pipe.run("install docker on windows", docs)
# out["trace"] = [{'ranker':'overlap','in':10,'out':10},
#                 {'ranker':'cross','in':10,'out':5}]
```

Normalizations: `none`, `minmax`, `zscore`, `softmax` (temperature). Per-stage
`keep` pruning, `min_score` filter, `top_k`, dedupe by doc id.

## Ranking metrics (native)

`ndcg@k` (exponential gain `2^rel-1`), `mrr@k`, `map@k`, `precision@k`,
`recall@k`, `hit@k` — aur `evaluate(qrels, results, specs)` mean + per-query.

```python
RR.evaluate({"q1": {"d2": 1, "d1": 1}},
            {"q1": ["d2", "d9", "d1"]},
            ["ndcg@5", "mrr@5", "map@5", "recall@5"])
```

## Store + search (persisted collections)

```python
st = RR.store()
st.create("kb", docs)                     # [{id, text, meta}, ...]
st.add_docs("kb", [{"id": "x", "text": "..."}])
RR.search_collection("kb", "docker install", ranker="cross", top_k=3)
st.set_qrels("kb", {"q1": {"d2": 1}})
```

State: `brain/data/rerank_state.json` (`OKTIMAS_RERANK_STATE` override),
audit `brain/data/rerank_audit.jsonl` (`OKTIMAS_RERANK_AUDIT`).

## Tool (`rerank`) / command (`rerank`)

```
rerank check | stats | rankers | metrics | collections
rerank create <name>
rerank add <name> <text ya JSON list>
rerank show <name> [n]
rerank run <name> <query...> [ranker]
rerank score <query> <doc...>
rerank fuse {"lists": [...], "weights": [...], "k": 60}
rerank eval {"qrels": {...}, "results": {...}} 
rerank qrels <name> {"q1": {"d1": 1}}
rerank demo | bench [n] | audit [n] | verify | drop <name>
```

Registry tool `rerank` args: `op, collection, query, docs, ranker, top_k,
payload, metrics, limit, normalize, min_score`.

## Verification (measured, is repo mein)

`tests/test_rerankers_layer.py` — **97/97 OK** (`python -m unittest
tests.test_rerankers_layer`, ~3.3s): text prep, BM25 (ranking, ties, b effect),
TF-IDF cosine = 1.0 identical, overlap coverage + phrase bonus, cross features
(ranges, proximity, weight override), ColBERT token vectors + MaxSim,
RRF fusion/weights/errors, cascade pruning, listwise (offline determinism,
LLM permutation, LLM failure fallback, secret masking), pipeline (trace,
min_score, minmax/zscore/softmax, invalid config), metrics hand-computed
(DCG, nDCG, MRR, MAP, P/R/hit, evaluate means, errors), store (create/add/
dedupe/persist/corrupt), tool ops + router, audit chain + tamper + no doc text,
6-thread concurrency.

Measured on this machine (`demo()` — 10 docs, 5 queries, top-5):

| Ranker | nDCG@5 | MRR@5 | ms/query |
|---|---|---|---|
| colbert | **0.9866** | 1.000 | 9.26 |
| bm25 | 0.9652 | 1.000 | 0.44 |
| tfidf | 0.9652 | 1.000 | 0.54 |
| overlap | 0.9652 | 1.000 | 0.69 |
| cross | 0.9652 | 1.000 | 0.65 |
| rrf | 0.9652 | 1.000 | 1.23 |
| cascade | 0.9652 | 1.000 | 1.36 |
| listwise (offline default) | 0.6017 | 0.467 | 1.78 |

Fusion (bm25 + cross, RRF k=10): **nDCG@5 0.9652, MRR 1.000**.

Latency at 500 synthetic docs (`bench(500)`, ms per query): bm25 **34.5**,
tfidf 36.5, overlap 52.0, cross 63.1, cascade 66.8, rrf 92.4, listwise 116.7,
colbert **1061.3**.

## Limitations (honest)

- **Koi neural cross-encoder nahi.** Upstream ke T5/FlashRank/Jina/Cohere
  rankers ko model weights ya API keys chahiye; yahan deterministic feature
  scoring hai. Neural quality chahiye to `ListwiseRanker(llm_fn=...)` ya apna
  ranker inject karo — layer ka interface wahi hai.
- `colbert` ka MaxSim hashed token vectors par hai (learned embeddings nahi) —
  ordering useful, absolute score semantic nahi. Aur ~1s/500 docs (pure
  Python, token-pair loop) — bade corpus par shortlist ke baad use karo.
- `listwise` ka **offline default** (Borda over windows) kamzor hai (demo:
  nDCG 0.60). Asli faida tab hai jab aap `llm_fn` do — layer khud network
  call nahi karti.
- Metrics nDCG exponential gain use karte hain; graded relevance 0-3 ke liye
  theek, binary ke liye bhi standard.
- Store single-writer, atomic JSON; collection caps `MAX_DOCS = 20 000`,
  `MAX_DOC_CHARS = 100 000`, query `MAX_QUERY_CHARS = 4 000`.
- Koi training/fine-tuning/GPU/batching nahi — pure Python.

## Files

- `brain/rerankers_layer.py` — implementation (rankers, pipeline, metrics,
  store, tool, router)
- `tests/test_rerankers_layer.py` — 97 tests
- `external/rerankers/{LICENSE (Apache-2.0 verbatim), ORIGIN.md}`
- Registry: tool `rerank`; route `rerank|reranker` in `brain/master_brain.py`
