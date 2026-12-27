# LanceDB Layer — embedded columnar DB (`brain/lancedb_layer.py`)

Status: **DONE** (54-repo queue, row #31 — pehle `NONE`, ab NATIVE).
License: **Apache-2.0** (lancedb/lancedb) — verbatim text in `external/lancedb/`.
Stdlib-only, offline, deterministic (`SEED = 1337`), zero network calls.

## Kyun (gap)

#30 FAISS ANN index deta hai, #33 GraphRAG knowledge graph — par koi
**schema-aware embedded table database** nahi thi. Row store ke bina:
filtered vector search, upsert, versioning/time-travel, scalar index ya
BM25+vector hybrid retrieval possible nahi tha.

## Kya bana

| Feature | Native implementation |
|---|---|
| Schema | `Schema`/`Field`: `str`, `int`, `float`, `bool`, `vector(dim)` + inference + coercion |
| Write path | `add`, `merge_insert(rows, on=..., when_matched="update\|skip")`, `delete(where)`, `update(where, values)` |
| Versioning | har mutation naya version; `versions()`, `checkout(v)` (read-only), `restore(v)` |
| Fragments | per-add fragment counts + `compact()` (compact_files parity) |
| Where clause | `=`, `==`, `!=`, `<>`, `>`, `>=`, `<`, `<=`, `IN`, `NOT IN`, `LIKE` (`%`/`_`), `IS [NOT] NULL`, `AND`/`OR`/`NOT`, parentheses |
| Scalar index | equality bitmap + sorted range table (bisect) |
| Vector index | `flat` (exact), `ivf_flat` (k-means lists + `nprobes`), `ivf_pq` (**residual** PQ + ADC), `refine_factor` |
| Filtering | `prefilter=True` (where → candidate rows → ANN) ya `prefilter=False` (post-filter) |
| FTS | inverted index + BM25 (`k1=1.2`, `b=0.75`) over Unicode tokens |
| Hybrid | `RRFReranker(k=60)` ya `LinearCombinationReranker(weight=0.7)` |
| Persistence | one atomic JSON database (`OKTIMAS_LANCEDB_STATE`) |
| Audit | hash-chained, redacted — row payloads kabhi log nahi |

Metrics: `l2` (squared, ascending), `cosine` (1 − cos), `dot` (−dot).

## Python API

```python
from brain import lancedb_layer as L

store = L.LanceDB("brain/data/lancedb_state.json")   # ya L.connect()
docs = store.create_table("docs", [
    {"id": "d1", "text": "FAISS builds vector indexes", "topic": "search",
     "year": 2024, "vec": [1.0, 0.0, 0.0]},
])
docs.add([{"id": "d2", "text": "LanceDB stores columnar tables",
           "topic": "storage", "year": 2026, "vec": [0.0, 1.0, 0.0]}])
docs.merge_insert([{"id": "d2", "text": "LanceDB versions tables",
                    "topic": "storage", "year": 2026, "vec": [0.0, 1.0, 0.0]}],
                  on="id")

docs.create_scalar_index("topic")
docs.create_vector_index("vec", kind="ivf_pq", metric="cosine",
                         num_partitions=8, num_sub_vectors=3, nbits=4)
docs.create_fts_index("text")

docs.search_vector("vec", [1, 0, 0], 3, where="topic = 'search'")
docs.search_text("text", "columnar versions", 3)
docs.hybrid_search("vec", "text", "columnar versions", [0, 1, 0], k=3)

v = docs.version
docs.delete("id = 'd2'")
docs.checkout(v).nrows      # 2  (time travel)
docs.restore(v)             # naya version, purana data
store.save()
```

## Tool (`lancedb`) / command (`lancedb` ya `lance`)

```
lancedb check | tables | stats
lancedb create <table> [json-rows]
lancedb add <table> <json-row|json-array>
lancedb upsert <table> <key> <json-row>
lancedb delete <table> <where>
lancedb update <table> <where> | <json>
lancedb rows <table> [where]
lancedb count <table> [where]
lancedb search <table> <vector-col> <1,2,3> [k]
lancedb fts <table> <text-col> <query> [k]
lancedb hybrid <table> <vector-col> <text-col> <query>|<vector>
lancedb index <table> <column>       # scalar ya vector (auto-detect)
lancedb versions <table>
lancedb checkout|restore <table> <version>
lancedb compact <table>
lancedb demo | bench | audit [n] | verify | reset
```

## Verification (measured, is repo mein)

`tests/test_lancedb_layer.py` — **124/124 OK** (22.1 s):

- Schema inference/coercion, unknown-column rejection, vector dim mismatch.
- Where grammar ka poora matrix (17 tests) + unknown column / syntax errors.
- `merge_insert` insert/update/skip, null-key rejection, delete/update counts.
- Version manifest, checkout read-only, restore-as-new-version, history cap.
- Scalar index equality/range vs brute force; index-narrowed `_positions`.
- BM25 multi-term ordering, where-filtered FTS, Unicode (Urdu) tokens.
- IVF recall **≥ 0.85** clustered 8-d fixture; PQ recall **≥ 0.5** with codes;
  refine_factor path; cosine/dot metrics; null-vector skipping.
- Prefilter restricts results; postfilter can return fewer; empty table safe.
- RRF + linear fusion, score ordering.
- Save/load round-trip, corrupt-state tolerance, drop table, stats shape.
- Audit: chain intact, no payload text logged, tamper detection.

`demo()` — **19/19 checks** (create, upsert-update, add, 4 where forms,
scalar index, vector search, prefilter, BM25, hybrid RRF, delete, checkout,
restore, compact, persistence round-trip, audit chain).

`bench()` — 600 rows, dim 16, k=5 (measured 2026-11-28):

| Step | Time |
|---|---|
| ingest 600 rows | 42.6 ms |
| IVF_FLAT build (8 partitions) | 112.0 ms |
| IVF_PQ build (8 partitions, 4 sub-vectors, 4-bit) | 2,166 ms |
| vector search (IVF) | 47.6 ms/query |
| filtered search (`where topic = 't0'`) | 62.9 ms/query |
| BM25 FTS | 6.5 ms/query |
| hybrid (vector + BM25 + RRF) | 102.0 ms/query |

## Engineering notes

- **Residual PQ:** upstream jaisa — residual `v − centroid` par sub-vector
  codebooks, ADC table query residual se banti hai (raw vector ke against nahi).
  Cosine metric ke liye ADC distance `d/2` se similarity distance mein convert
  hota hai (unit vectors par `‖a−b‖² = 2 − 2·cos`).
- **Index narrowing:** sirf **lone** `col = literal` comparison scalar index
  se narrow hota hai; `AND`/`OR`/parentheses ke baad parser `simple_eq` clear
  kar deta hai (warna galat candidate set aata).
- **Version caps:** in-memory 64 versions, persisted 8 — time travel recent
  history par kaam karta hai, poori immutable file history nahi.
- Rows with `None` vectors index se skip hote hain (search crash nahi karta).

## Limitations (honest)

- Pure Python + JSON: Arrow zero-copy nahi, lakhs rows par ms-scale nahi.
- IVF_PQ build kmeans-bound hai (600 rows par ~2.2 s); large tables par
  `ivf_flat`/`flat` zyada practical.
- FTS: BM25 + LIKE; phrase/proximity queries, stemming, analyzers nahi.
- Single-writer process; concurrent writers ke liye external lock chahiye.
- `checkout()` read-only hai (upstream checkout par likh sakte hain).
- Max rows `MAX_ROWS = 200_000`, max vector dim `4096`, max k `1000`.

## Files

- `brain/lancedb_layer.py` — implementation + tool + command handler
- `tests/test_lancedb_layer.py` — 124 tests
- `external/lancedb/{LICENSE,ORIGIN.md}` — provenance (Apache-2.0)
- Registry: tool `lancedb`; routes `lancedb|lance` (`brain/master_brain.py`)
- State: `brain/data/lancedb_state.json`; audit:
  `brain/data/lancedb_audit.jsonl` (`OKTIMAS_LANCEDB_STATE` /
  `OKTIMAS_LANCEDB_AUDIT` se override)
