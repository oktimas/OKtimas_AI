# FAISS Layer — native ANN engine (`brain/faiss_layer.py`)

Status: **DONE** (54-repo queue, row #30 — pehle `PATTERN`, ab NATIVE).
License: MIT (facebookresearch/faiss) — verbatim text in `external/faiss/`.
Stdlib-only, offline, deterministic (`SEED = 1337`), zero network calls.

## Kyun (gap)

Pehle vector search sirf exact scan tha (`pgvector_layer`, `vector_vault`
TF-IDF). Koi approximate nearest-neighbour (ANN) structure nahi thi — is liye
bade memory store par search linear time leta tha aur koi compression nahi
tha. Ab chaar index families hain jinhe task ke hisab se chuna ja sakta hai.

## Index families

| Index | Kab use karein | Trade-off |
|---|---|---|
| `flat` | Chhota set (< ~10k), 100% exact recall chahiye | O(n) per query, koi compression nahi |
| `ivf` | Medium set, speed chahiye | `nlist` lists + `nprobe` probe; recall < 100% |
| `hnsw` | Bade set, best speed/recall balance | Graph build time; memory ~`M` links per node |
| `pq` | Memory-constrained (embeddings compress) | Approximate distances (ADC); recall loss |

Metrics: `l2` (squared Euclidean, ascending), `ip` (inner product,
descending), `cosine` (similarity, descending — query aur db dono normalize).

## Python API

```python
from brain import faiss_layer as F

flat = F.IndexFlat(8, "cosine")
flat.add([[1, 0, 0, 0, 0, 0, 0, 0]], ["doc-1"], [{"lang": "en"}])
flat.search([1, 0, 0, 0, 0, 0, 0, 0], k=3, filter_meta={"lang": "en"})

ivf = F.IndexIVFFlat(8, nlist=32, nprobe=4)      # train() auto on first add
ivf.add(vectors, ids)

hnsw = F.IndexHNSWFlat(8, M=8, ef_construction=64, ef_search=32)
hnsw.add(vectors, ids)

pq = F.IndexPQ(8, m=4, nbits=4)                  # 4 bytes/vector vs 32
pq.add(vectors, ids)
```

Named store (persisted, atomic JSON):

```python
F.create_index("memory", "hnsw", 384, "cosine", M=16, ef_search=64)
F.add_vectors("memory", ["m1"], [[...]], [{"src": "chat"}])
F.search("memory", query_vec, 5)
F.remove_vectors("memory", ["m1"])
F.range_search("memory", query_vec, radius=0.25)
```

## Tool (`faiss_index`) / command (`faiss`)

```
faiss check
faiss stats
faiss list
faiss create <name> <flat|ivf|hnsw|pq> <dim> [metric]
faiss add <name> <id> <1,2,3,...>
faiss search <name> <k> <1,2,3,...>
faiss range <name> <radius> <1,2,3,...>
faiss get <name> <id>
faiss remove <name> <id,id>
faiss drop <name>
faiss demo
faiss audit [n]
faiss verify
```

Registry ke through richer arguments: `params` (JSON: `nlist`, `nprobe`, `M`,
`ef_construction`, `ef_search`, `m`, `nbits`, `seed`), `meta` (JSON filter),
aur bulk add via `params='{"ids": [...], "vectors": [[...]], "meta": [{...}]}'`.

## Verification (measured, is repo mein)

`tests/test_faiss_layer.py` — **55/55 OK**:

- Flat exact parity with brute-force sorted order (bit-for-bit ranking).
- Cosine ranking sanity (`east > near > north > west`).
- IVF recall on 240 clustered 8-d vectors, `nlist=6`, `nprobe=2`: **≥ 0.85**.
- HNSW recall same data, `M=8`, `ef_construction=64`, `ef_search=64`: **≥ 0.85**
  (measured 1.00 on the clustered fixture).
- PQ `m=4`, `nbits=4`: decode MSE < 0.05, compression > 5x, recall ≥ 0.5.
- Persistence round-trip for all four kinds (search results identical).
- Metadata filters (scalar + list membership), range search, remove, reconstruct.
- Deterministic k-means (same seed → identical centroids/assignments).
- Hash-chained audit: vector values never logged, tampering detected.
- Tool bridge + `faiss` command router (errors return `❌`, never raise).

Extra engineering note: naive "keep M closest" HNSW pruning clumps all links
inside one dense cluster and collapses recall to 0.3. The layer uses the paper's
Algorithm-4 diverse-neighbor heuristic plus a connectivity-repair bridge pass;
measured recall on the fixture went 0.30 → 1.00 without raising `M`.

## Limitations (honest)

- Pure Python: throughput lakhs/sec nahi, thousands/sec scale.
- No OPQ rotation, no IVFPQ combination, no GPU, no float32 memory layout.
- HNSW is single-writer; concurrent inserts need external locking.
- PQ search supports `l2` only; `cosine`/`ip` PQ ke liye flat/IVF/HNSW use karein.
- `range_search` on IVF/PQ is a full scan (approximate ANN range search nahi).
- Max vectors per index: `MAX_VECTORS = 200_000`, max dim `4096`.

## Files

- `brain/faiss_layer.py` — implementation (indexes, k-means, PQ, store, tool)
- `tests/test_faiss_layer.py` — 55 tests
- `external/faiss/{LICENSE,ORIGIN.md}` — provenance
- Registry: tool `faiss_index`; command route `faiss` in `brain/master_brain.py`
- State: `brain/data/faiss_state.json`; audit: `brain/data/faiss_audit.jsonl`
  (override with `OKTIMAS_FAISS_STATE` / `OKTIMAS_FAISS_AUDIT`)
