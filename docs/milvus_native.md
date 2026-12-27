# Milvus Native Layer — `brain/milvus_native.py`

Native stdlib-only port of [Milvus](https://github.com/milvus-io/milvus) (Apache-2.0)
for OKTIMAS. No `pymilvus`, no server, no network, no model download — one JSON
file holds the whole store and every operation works offline.

Repo #26 in `docs/REPO_54_INTEGRATION_TRACKER.md` was a 81-line thin adapter
(`brain/milvus_layer.py`). That file is untouched; this is the real layer, exactly
like `mem0_native` sat beside `mem0_layer`.

## Quick start

```python
from brain.milvus_native import MilvusClient, embed_text, RRFReranker

client = MilvusClient()                       # brain/data/milvus_native_state.json
client.create_collection("notes", dimension=8, metric_type="COSINE")
client.insert("notes", [{"id": 1, "vector": embed_text("dell xps laptop", 8)}])

client.search("notes", [embed_text("laptop", 8)], limit=3)[0]
# [{'id': '1', 'distance': 0.98.., 'entity': {'id': 1, 'vector': [...]}}]
```

CLI / chat router (`milvus_native | milvusdb | milvus_vec | milvusnative`):

```
milvus_native check
milvus_native createtext notes 8
milvus_native inserttext notes 1 hassan bought a dell xps laptop
milvus_native search notes [1.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0] 3
milvus_native query notes year >= 2024 and city in ["karachi"]
milvus_native fulltext notes title dell laptop
milvus_native demo
```

Registry tool: `milvus_native` (851 tools total after registration).

## Ported surface

| Area | Implemented |
| --- | --- |
| Lifecycle | `create_collection`, `drop_collection`, `has_collection`, `list_collections`, `describe_collection`, `get_collection_stats`, `load_collection`, `release_collection`, `flush` |
| Schema | field types `INT64/INT32/INT16/INT8/FLOAT/DOUBLE/BOOL/VARCHAR/STRING/JSON/FLOAT_VECTOR/SPARSE_FLOAT_VECTOR`, primary field, `auto_id` (int and VARCHAR), `max_length`, dynamic fields |
| Writes | `insert`, `upsert` (insert/update counters), `delete` by ids **or** expr, duplicate-primary rejection |
| Reads | `get` (requested order preserved), `query` (expr + `output_fields` + `limit`/`offset`) |
| Expressions | `== != <> < <= > >=`, `in`, `not in`, `like`/`not like` (`%` wildcards), `is [not] null`, `and`/`or`/`not`, parentheses, list literals, int/float/string/bool literals |
| Search | `search(data=[vec,...])` multi-query, `limit`, `offset`, `filter`, `output_fields`, `anns_field`, `partition_names`, `radius`/`range_filter` |
| Metrics | `COSINE` + `IP` (higher better), `L2` (squared distance, lower better) |
| Indexes | `FLAT` (exact), `IVF_FLAT` (deterministic k-means, `nlist`/`nprobe`), `HNSW` (house `faiss_layer` graph → exact rescore), `AUTOINDEX` (picks by row count) |
| Partitions | `create_partition`, `drop_partition`, `has_partition`, `list_partitions`, `load_partitions`, `release_partitions`, per-partition insert/search scope |
| Aliases | `create_alias`, `alter_alias`, `drop_alias`, `has_alias`, `list_aliases`; alias resolution on every read |
| Sparse | `SPARSE_FLOAT_VECTOR` fields, inner-product sparse search |
| Text | `full_text_search(text_field, query)` — BM25 (k1=1.2, b=0.75) |
| Hybrid | `hybrid_search(requests, ranker)` with `RRFReranker(k)` and `WeightedRanker(*weights)` (min-max normalised) |
| Ops | atomic JSON persistence + mtime cache, hash-chained audit (`verify_audit`), `demo()`, `bench()` |

## Design decisions

- **Exact truth, approximate speed.** Milvus' ANN indexes return *approximate*
  neighbours. Here `IVF_FLAT` and `HNSW` only **generate candidates**; every
  candidate is rescored exactly, so results are always the true top-k of the
  scanned set. No recall loss, no training drift.
- **k-means is deterministic.** Cluster seeds are picked by farthest-point
  selection with a fixed order, so the same vectors always build the same index
  (Python's `random` order or `hash()` salts would break reproducibility and
  `repo_kit.embed`, which uses salted `hash()`).
- **HNSW is reused, not rewritten.** `brain/faiss_layer.py` already ships a
  native HNSW graph; Milvus delegates candidate generation to it and rescores.
  If faiss_layer is missing, search silently falls back to exact scan
  (`stats()["hnsw_backend"] == "exact-fallback"`).
- **One atomic file, cached by `(mtime_ns, size)`.** Writes go through
  `os.replace`, so a crash never leaves half a store. A corrupt file is treated
  as an empty store instead of raising.
- **`bool` is not an `int`.** `{"year": True}` is rejected — Milvus' own Go
  schema check would reject it too, and JSON makes the two easy to confuse.

## Measured numbers (this machine, `bench`)

| Rows | Dim | insert ms/row | search ms | filtered ms | query ms | fulltext ms | state |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 200 | 16 | 0.028 | 2.31 | 2.07 | 0.46 | 2.76 | 0.03 MB |
| 1,000 | 16 | 0.031 | 17.76 | 10.56 | 2.20 | 23.91 | 0.16 MB |
| 3,000 | 16 | 0.035 | 51.79 | 24.39 | 4.73 | 40.57 | 0.49 MB |

Search cost is linear in scanned rows (exact rescore), so budget ~17 µs/row/query
at dim 16. The audit chain adds one SHA-256 per operation.

## Honest limits

- **No IVF/HNSW pruning in the final answer.** Candidate generation is real, but
  the rescore pass walks every candidate — a 1M-row collection is not practical
  here. For that scale use `brain/faiss_layer.py` (pure-Python HNSW, still far
  from a C++ server) or a real Milvus instance.
- **No distributed features**: no shards, no replicas, no message queue, no
  consistency levels, no `num_partitions` hash routing, no TTL, no compaction.
- **No `IVF_PQ`/`SCANN`/`GPU` indexes**, no scalar index acceleration (queries
  are linear scans), no `group_by`, no `search_iterator`, no bulk-import
  (`bulk_insert`), no `dynamic_schema` toggle.
- **Partitions are labels, not files**: they scope reads/writes logically inside
  the same JSON file.
- **`delete` follows Milvus semantics** — it removes rows immediately, with no
  tombstone/logical-delete window, and deletes by expression are not atomic with
  respect to concurrent writers in other processes (single-writer assumption).
- **Storage is one JSON file**: every write rewrites it. Fine for tens of
  thousands of small rows; not a storage engine.
- **`full_text_search` is BM25 over `[a-z0-9]+` tokens** — no stemming, no
  synonyms, no analyzer plugins, no sparse-lexical index persistence.
- **Reranker scores are not Milvus' exact numbers.** RRF uses `1/(k+rank)`;
  weighted fusion min-max normalises each request. Ordering is faithful, values
  are not comparable across versions.

## Tests

```
python -B tests/test_milvus_native.py     # 157 tests, ~1.4 s
```

`demo()` self-checks 31 behaviours on a throwaway store (schema, CRUD,
expressions, search, filters, partitions, alias, hybrid, BM25, sparse,
load/release, persistence, audit).
