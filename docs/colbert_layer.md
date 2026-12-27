# ColBERT Layer — late interaction retrieval (`brain/colbert_layer.py`)

Status: **DONE** (54-repo queue, row #41 — pehle `PATTERN`, ab NATIVE).
License: **MIT** (stanford-futuredata/ColBERT) — verbatim text in
`external/colbert/`. Stdlib-only, offline, deterministic (`SEED = 1337`).

## Kyun (gap)

#38 dense embeddings ek vector per text deta hai, #40 ka `colbert` ranker
sirf single-vector similarity karta hai. **Asli ColBERT** ka core — per-token
document vectors + MaxSim late interaction + PLAID pruning + residual
compression — missing tha. Isi liye exact-phrase aur rare-token queries par
single-vector retrieval se better discrimination milti hai.

## Kya bana

| Upstream concept | Native implementation |
|---|---|
| WordPiece tokenizer | `wordpiece_lite()` — short words whole, long words 4-char `##` chunks |
| BERT token embeddings | `_token_vector()` — signed blake2b hashing, L2 normalized, 3-salt mix, chunked for dim > 64 |
| `Σ_i max_j q_i·d_j` | `maxsim()` |
| Query encoder / doc encoder | `ColBERT.encode_query` / `encode_doc` (+ `max_length` truncation) |
| Query augmentation | `ColBERTConfig(augment=True)` → `[mask]` pad tokens |
| PLAID index | `ColBERTIndex.build` — token-level k-means centroids + centroid→(doc, token) lists |
| Centroid interaction | `_centroid_scores()` (max dot per centroid) |
| PLAID pruning | `_prune(nprobe, ncells)` — global top-nprobe ∪ per-token top-ncells |
| Candidate rerank | candidates from centroid lists → exact `maxsim` |
| Residual compression | `ResidualCodec` — nearest centroid + per-dim `nbits` codes |
| Rerank | `rerank()` / `search_exact()` |
| Evaluation | `evaluate_retrieval()` — recall@k, MRR, nDCG@k, exact agreement |

## Python API

```python
from brain import colbert_layer as C

cfg = C.ColBERTConfig(dim=32, num_centroids=16, nprobe=2, ncells=4, nbits=2)
idx = C.ColBERTIndex(cfg)
idx.build([{"id": "d1", "text": "FAISS builds vector indexes"},
           {"id": "d2", "text": "LanceDB stores columnar tables"}])

idx.search("vector indexes", k=3)          # PLAID path
idx.search_exact("vector indexes", k=3)    # brute-force MaxSim (ground truth)

compressed = C.ColBERTIndex(cfg)
compressed.build(docs, compress=True)      # residual codes
compressed.stats()["compression"]          # measured ratio

C.evaluate_retrieval(idx, queries, {"q": ["d1"]}, k=5)

enc = C.ColBERT(cfg)
enc.score("vector indexes", "FAISS builds vector indexes")
enc.rerank("token budgets", [{"id": "x", "text": "token budgets"}], k=1)
```

## Tool (`colbert`) / commands

```
colbert check | stats
colbert index <doc||doc||doc>
colbert search <query> [k]
colbert rerank <query> | <doc||doc>
colbert encode <text>
colbert maxsim <query> | <doc>
colbert eval <query||query> [k]
colbert demo | bench | audit [n] | verify | reset
```

## Verification (measured, is repo mein)

`tests/test_colbert_layer.py` — **87/87 OK**:

- Tokenizer: `##` subword reconstruction, max_len, Unicode (Urdu), numbers.
- Token embeddings: unit norm, determinism, token separation, **dim 96**
  (blake2b 64-byte chunking bug ka regression test).
- MaxSim: empty → 0, self-similarity > 0.9, unrelated lower, query-length
  monotonicity, bounded by token count.
- Config clamps + unknown-key tolerance.
- Encoder: query/doc max lengths, augmentation, batch scoring, rerank ids.
- Residual codec: untrained raises, round-trip error < 0.5, **more bits ⇒
  lower error**, bytes/token math, empty training safe.
- Index: build stats, ids/metas validation, empty index, deterministic search,
  probe-all equals exact ranking, `nprobe`/`ncells` pruning bounds, candidates
  limit, compressed-index top-1 preserved, compression ratio > 1.5.
- Evaluation: perfect recall/MRR/nDCG 1.0, empty qrels zeros, partial MRR 0.5.
- Persistence round-trip + corrupt/missing state; audit chain, no raw text,
  tamper detection; tool + command router (incl. `❌` on bad input).

`demo()` — **16/16 checks**.
`bench()` — 120 docs, dim 32, k=5 (measured 2026-11-28):

| Step | Value |
|---|---|
| build (index 2,082 tokens, 8 centroids) | 894.5 ms |
| PLAID search | 106.1 ms/query |
| exact MaxSim scan | 203.6 ms/query |
| compressed build (2-bit) | 2,388.9 ms |
| compression ratio | **21.33×** (32-d float32 → 12 bytes/token) |
| compressed search | 171.9 ms/query |

PLAID path exact scan se ~1.9× fast hai is corpus par; pruning jitna aggressive
hoga (chhote `nprobe`/`ncells`), utna fast par recall trade-off.

## Engineering notes

- **blake2b cap:** `digest_size` max 64 bytes hai — `dim * 2` bhejna 33+ dims
  par crash karta tha. Ab har 64 dims ka block alag digest se banta hai
  (`_token_vector`), aur 384/1024-dim BGE path bhi isi se safe hai.
- **Doc ids:** `build()` dict rows ka `id` field izzat karta hai; warna
  `d00000`-style positional ids.
- Centroid candidate scoring per (centroid, doc) ek dafa add hota hai — warna
  jitne tokens us centroid mein hain utna score inflate ho jata.
- Empty probe (pruning miss / tiny corpus) par exact path fallback chalta hai.

## Limitations (honest)

- **Model quality nahi:** BERT weights ki jagah deterministic hashing. Exact
  phrase matching aur rare tokens par acha, paraphrase/synonym semantics par
  kamzor (learned embeddings jaisa nahi).
- `augment_query` ke `[mask]` tokens participate karte hain (upstream mein
  learned embeddings hote hain) — default off.
- Residual codec per-dim min/max quantization hai (ColBERTv2 k-means cutoffs);
  reconstruction error 2-bit par ~0.2–0.37 (8-d fixture).
- Build kmeans-bound (120 docs ≈ 0.9 s; compressed build ≈ 2.4 s).
- Single process; index append/update nahi (change par rebuild).
- `MAX_DIM = 512`, `MAX_TOKENS = 512`, `MAX_K = 200`.

## Files

- `brain/colbert_layer.py` — implementation + tool + command handler
- `tests/test_colbert_layer.py` — 87 tests
- `external/colbert/{LICENSE,ORIGIN.md}` — provenance (MIT)
- Registry: tool `colbert`; routes `colbert|colbertv2|late_interaction`
- State: `brain/data/colbert_state.json`; audit:
  `brain/data/colbert_audit.jsonl` (`OKTIMAS_COLBERT_STATE` /
  `OKTIMAS_COLBERT_AUDIT`)
