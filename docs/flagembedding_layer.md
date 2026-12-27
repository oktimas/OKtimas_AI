# BGE / FlagEmbedding Layer (`brain/flagembedding_layer.py`)

Status: **DONE** (54-repo queue, row #39 — pehle `NONE`, ab NATIVE).
License: **MIT** (FlagOpen/FlagEmbedding) — verbatim text in
`external/flagembedding/`. Stdlib-only, offline, deterministic.

## Kyun (gap)

#38 ke generic embeddings the, par BGE ka **retrieval recipe** missing tha:
query-only instruction prefix, `encode_queries` vs `encode_corpus` asymmetry,
BGE-M3 ke dense + sparse + multi-vector modes ka weighted score, reranker
`compute_score` aur hard-negative mining.

## Kya bana

| Upstream | Native |
|---|---|
| `FlagModel.encode(..., normalize_embeddings, max_length)` | `BGEEmbedder.encode()` |
| `query_instruction_for_retrieval` | query par hi lagta hai (`encode_queries`), corpus par nahi |
| `BGEM3FlagModel.encode(return_dense/sparse/colbert_vecs)` | `BGEM3Embedder.encode_multi()` |
| `weights_for_different_modes` (0.4 / 0.2 / 0.4) | `DEFAULT_WEIGHTS` + `hybrid_score(weights=...)` |
| `FlagReranker.compute_score(pairs, normalize=True)` | sigmoid-normalized score + `rerank()` |
| hard negatives | `mine_hard_negatives(top_n, margin)` |
| `util.semantic_search` | `semantic_search()` |
| model cards | `MODEL_CARDS` (bge-small/base/large-en-v1.5, bge-m3, rerankers) |
| eval | `evaluate_retrieval()` (recall/MRR/nDCG) |

Encoding: word + bigram signed hashing (blake2b, chunked 64-dim blocks),
sublinear tf, L2 normalize. Sparse mode: normalized lexical weights.

## Python API

```python
from brain import flagembedding_layer as B

emb = B.BGEEmbedder("bge-small-en-v1.5", dim=384)
qv = emb.encode_queries(["vector indexes"])          # instruction lagta hai
dv = emb.encode_corpus(["FAISS builds vector indexes"])  # nahi lagta
emb.semantic_search("vector indexes", corpus, k=5)
emb.similarity("agent", "memory")

reranker = B.FlagReranker("bge-reranker-base")
reranker.compute_score([("query", "passage")])        # 0..1
reranker.rerank("token budgets", docs, k=3)

m3 = B.BGEM3Embedder("bge-m3", dim=1024, colbert_dim=32)
m3.encode_multi("text")            # dense + sparse + colbert
m3.hybrid_score("query", "doc", weights=(0.4, 0.2, 0.4))
m3.search_multi("query", corpus, k=5)

B.mine_hard_negatives(emb, queries, corpus,
                      positives={"q": ["d1"]}, top_n=5, margin=0.05)
B.evaluate_retrieval(emb, queries, corpus, qrels, k=5)
```

## Tool (`bge`) / commands

```
bge check | models
bge encode <text>                       # model="bge-m3" → m3 modes
bge search <query> | <corpus||corpus> [k]
bge score <query> | <passage>
bge rerank <query> | <doc||doc> [k]
bge m3 <query> | <passage> [weights]
bge mine <query> | <corpus||corpus> [k]
bge demo | bench | audit [n] | verify
```

## Verification (measured, is repo mein)

`tests/test_flagembedding_layer.py` — **86/86 OK**:

- Hashing: shape/norm, determinism, empty, truncation, **dim 384** (64-byte
  blake2b cap regression).
- Sparse weights: max 1.0, sublinear tf, sparse dot/cosine, empty safety.
- Dense embedder: card dims, unknown model fallback, dim clamp, single/list
  encode, normalize on/off, instruction only on queries, max_length,
  similarity symmetry/matrix, semantic_search ordering + dict ids + id
  mismatch, counter, stats.
- M3: three modes, sparse normalized, hybrid ordering, weights validation and
  custom weights (sparse-only == sparse score), search_multi ids, stats.
- Reranker: feature shape, perfect-match coverage/bigram = 1.0, score in
  [0,1], unrelated lower, batch, unnormalized mode, rerank ids/order, clamp,
  empty-query low score.
- Hard negatives: positives excluded, top_n, no-positive fallback, margin
  monotonicity, best-positive score.
- Evaluation: perfect = 1.0, empty qrels zeros, partial MRR, missing doc 0.
- Audit chain/no raw text/tamper; tool + router error paths.

`demo()` — **16/16 checks**.
`bench()` — 200 docs, dim 128, k=5 (measured 2026-11-28):

| Step | Value |
|---|---|
| encode 200 docs | 250.9 ms |
| dense semantic search | 212.3 ms/query (full scan, 200 docs) |
| rerank 200 docs | 11.2 ms/query |
| M3 search 50 docs (3 modes) | 104.0 ms/query |

## Engineering notes

- **Instruction asymmetry** deliberately tested: query par prefix, corpus par
  nahi — warna BGE v1.5 retrieval degrade karta hai.
- **Sparse-only control:** `weights=(0,1,0)` par hybrid score exactly sparse
  cosine ke barabar aata hai — weights ka wiring verify karta hai.
- **blake2b cap:** dim > 64 ke liye 64-byte blocks (`_hash_vector`), warna
  384/768/1024 cards crash karte the.
- `semantic_search` dict rows ka `id` use karta hai (positional fallback).

## Limitations (honest)

- **No neural weights:** BERT/XLM-R checkpoints nahi, PyTorch nahi, GPU nahi.
  Recipe port hui hai, accuracy nahi — hashed embeddings paraphrase par kamzor.
- Sparse weights corpus IDF ke baghair (learned `SparseLinear` nahi).
- Reranker cross-encoder nahi — lexical coverage/bigram/proximity/length +
  sigmoid; long-document semantic re-ranking learned model jaisa nahi.
- Dense search linear scan hai (200 docs ≈ 212 ms); bade corpus par #30 FAISS
  index ke saath use karein.
- `bge-m3` 1024-dim card supported hai par 8192 context ka learned benefit
  nahi (native tokenizer truncation tak).

## Files

- `brain/flagembedding_layer.py` — implementation + tool + command handler
- `tests/test_flagembedding_layer.py` — 86 tests
- `external/flagembedding/{LICENSE,ORIGIN.md}` — provenance (MIT)
- Registry: tool `bge`; routes `bge|flagembedding|bge_m3`
- Audit: `brain/data/flagembedding_audit.jsonl`
  (`OKTIMAS_FLAGEMBEDDING_AUDIT`)
