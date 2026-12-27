# Chroma — native stdlib port (repo #27)

Upstream: [`chroma-core/chroma`](https://github.com/chroma-core/chroma) — **Apache-2.0** (license vendored verbatim at `external/chroma/LICENSE`, origin note at `external/chroma/ORIGIN.md`).

House implementation in `brain/chroma_native.py` (~1,470 lines). No `chromadb` package,
no server process, no network call, no API key, no model download. The legacy thin
adapter `brain/chroma_layer.py` (tool `chroma`) is untouched; this port is the real one.

## Quick start

```bash
python -B -c "from brain.chroma_native import demo; print(demo())"      # 26/26 checks
python -B tests/test_chroma_native.py                                   # 159 tests
```

Tool (`chroma_native`) and router (`chroma_native ...`):

```
chroma_native check
chroma_native stats
chroma_native collections
chroma_native create notes cosine          # l2 | cosine | ip
chroma_native addtext notes n1 hassan bought a dell xps 15
chroma_native query notes "dell laptop" 3
chroma_native get notes 10
chroma_native delete notes n1
chroma_native count notes
chroma_native peek notes
chroma_native demo | bench [n] | audit | verify | reset
```

Router aliases: `chroma_native`, `chromanative`, `chromadb`, `chroma_vec`.

## Ported surface (Chroma semantics, not a lookalike)

| Area | What is implemented |
|---|---|
| `Client` | `create_collection`, `get_or_create_collection`, `get_collection`, `list_collections`, `count_collections`, `delete_collection`, `reset`, `heartbeat`, per-client `embedding_function` |
| `Collection` | `add`, `upsert`, `update`, `get`, `query`, `delete`, `count`, `peek`, `modify` (rename + metadata merge), `name`, `id`, `metadata`, `len()` |
| `get` shape | Flat lists — `{"ids": [...], "documents": [...], "metadatas": [...], "embeddings": [...]}` |
| `query` shape | Nested per query — `{"ids": [[...]], "documents": [[...]], "distances": [[...]], ...}`, always sorted ascending by distance |
| `include` | `documents`, `metadatas`, `distances`, `embeddings` (defaults: query `metadatas,documents,distances`; get `metadatas,documents`); unknown field → `ChromaError` |
| `where` | Implicit equality, `$eq`, `$ne`, `$gt`, `$gte`, `$lt`, `$lte`, `$in`, `$nin`, `$and`, `$or` (nested) |
| `where_document` | `$contains`, `$not_contains`, `$regex`, `$and`, `$or` |
| Spaces | `l2` = squared L2, `cosine` = 1 − cos, `ip` = 1 − dot (from `metadata={"hnsw:space": ...}`) |
| Embedding function | Any callable `Sequence[str] -> Sequence[Sequence[float]]`; per collection, per client, or per call |
| Errors | `ChromaError`, `DuplicateIDError`, `NotFoundError` — mirroring Chroma's validation messages |
| Storage | One atomic JSON file (`os.replace`), env `OKTIMAS_CHROMA_NATIVE_STATE` |
| Audit | Hash-chained, redacted jsonl (`OKTIMAS_CHROMA_AUDIT`), `verify_audit()` |

Validation that is really enforced (each has a test):

* duplicate IDs in one batch → `DuplicateIDError`
* `add` on an existing ID → `DuplicateIDError` (`upsert` overwrites instead)
* missing collection → `NotFoundError`
* vector dimension mismatch against the collection → `ChromaError`
* metadata values other than `str/int/float/bool` → `ChromaError` (`None` values dropped)
* `update` for an unknown ID → `NotFoundError`
* `delete` with no selector → `ChromaError`
* bool vs int in a filter are **not** equal (`{"flag": True}` does not match `flag=1`)

## Offline embedding function

`HashingEmbedder` — word + bigram + char-trigram features, signed `blake2b` buckets
(256-d default), L2 normalised, unit-norm vectors, stable across processes. Deterministic
on purpose so the filter/space code is testable without weights. **This is not a trained
model**: it will not find zero-overlap paraphrases. Inject a real one when you have it:

```python
from brain.chroma_native import Client
client = Client()
client.embedding_function = lambda texts: my_model.encode(texts).tolist()
```

## Decision table

| Need | Use |
|---|---|
| Chroma's collection/filter API with documents + metadata | `chroma_native` |
| Exact distances over <100k vectors | `chroma_native` (exact scan) |
| HNSW / IVF / PQ / recall-vs-speed knobs | `brain/faiss_layer.py` (tool `faiss_index`) then `to_faiss` bridge pattern |
| Columnar schema, versioning, SQL-ish `where`, hybrid BM25 | `brain/lancedb_layer.py` (tool `lancedb`) |
| Legacy `chroma` tool shape | `brain/chroma_layer.py` (unchanged) |

## Measured (this machine, Python 3.15, OneDrive folder)

`bench(300)`: add **0.44 ms/doc**, query **21.5 ms/q**, filtered query (`$in`) **10.2 ms/q**,
get(50) **0.4 ms**, state 0.38 MB.
`bench(1000, 10)`: add **0.63 ms/doc**, query **49.5 ms/q**, filtered **22.6 ms/q**, state 1.28 MB.

Two measured performance fixes during the build:

1. every read re-parsed the whole state JSON (39 ms per `count()` at 300 docs) → in-memory
   state cache validated by file `(mtime_ns, size)`: `count()` 39 ms → **0.16 ms**;
2. every distance recomputed both vector norms (120 ms per query) → doc norms precomputed
   once per query batch: query 120 ms → **21.5 ms**, filtered 107 ms → **10.2 ms**.

## Honest limits

* **No HNSW graph.** Search is an exact linear scan. That is accurate (recall 1.0) but
  O(n) per query — Chroma's whole point is the approximate index. For large collections
  use the FAISS layer.
* No HTTP server, no `chroma run`, no multi-tenant/serverless mode, no collection
  `configuration` beyond `hnsw:space`.
* `where` does not support Chroma's newer `$and`-over-document keys or metadata
  `$contains`; only the operators listed above.
* Single-writer JSON store (Last writer wins). The in-memory cache is keyed on file
  stamp, so a second process writing the same file is picked up on the next read but
  concurrent writes can still clobber.
* Embeddings are hashes unless you inject a model.
* No `$rename`/`configuration` migrations; `modify` merges metadata instead of replacing.
