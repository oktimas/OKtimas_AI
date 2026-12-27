# Mem0 Layer — `brain/mem0_layer.py`

House port #2 of the 54-repo queue (upgrade candidate): **Mem0** — the memory
layer for AI agents. Upstream: <https://github.com/mem0ai/mem0> (Apache-2.0,
verified verbatim in `external/mem0/LICENSE`, 11,349 bytes, 2026-11-29).

Native **stdlib-only** port: no `mem0ai` package, no network, no API key, no
vector DB service. Deterministic hashed embeddings replace the embedding model;
the LLM fact-extractor is rule-based by default and accepts an injected callable
(`llm=fn`) that returns `{"facts": [...]}`.

Legacy thin adapter `brain/mem0_integration.py` (tool `mem0`) stays untouched for
backward compatibility. Native entry points: **tool `mem0_native`**, router
`mem0native` (`mem0_layer`, `mem0n` aliases).

---

## 1. Quick start

```python
from brain import mem0_layer as mem0

m = mem0.Memory()                                     # default collection
m.add("I like cricket. I live in Karachi.", user_id="alice")
m.search("cricket", user_id="alice", limit=3)
m.get_all(user_id="alice")
m.update("<id>", "Alice likes hockey")
m.delete("<id>")
m.history("<id>")
```

Graph memory:

```python
m = mem0.get_memory("oktimas_mem0")                   # graph on by default here
m.add("I work at Acme.", user_id="alice")
m.graph.triples()            # [{'source': 'alice', 'relation': 'works_at', ...}]
m.graph.search("acme")
m.graph.neighbors("acme")
```

Tool / router:

```python
mem0.tool_mem0("add", text="I prefer Roman Urdu.", user_id="hassan")
mem0.tool_mem0("search", query="Roman Urdu", user_id="hassan")
mem0.handle_mem0_command("mem0native graph acme")
```

Environment:

| var | meaning |
|---|---|
| `OKTIMAS_MEM0_STATE` | store JSON path (default `brain/data/mem0_state.json`) |
| `OKTIMAS_MEM0_AUDIT` | hash-chained audit log path |

---

## 2. Ported surface

| Mem0 | Native |
|---|---|
| `Memory.add(messages, user_id/agent_id/run_id, metadata, infer)` | same, plus `memory_type` |
| `Memory.search(query, user_id, limit, filters, threshold)` | same, plus `rerank` |
| `Memory.get(id)` | `Memory.get(id)` |
| `Memory.get_all(...)` | `Memory.get_all(..., limit, filters)` → `{"results", "count"}` |
| `Memory.update(id, data)` | accepts `str` or `{"memory", "metadata"}` |
| `Memory.delete(id)` / `delete_all(...)` | same |
| `Memory.history(id)` | per-memory ADD/UPDATE/DELETE trail |
| `Memory.reset()` | clears memories + history |
| `MemoryClient` (platform) | local façade + `users()`, `delete_users()`, `feedback()` |
| `MemoryConfig.from_dict(...)` | `vector_store` / `embedder` / `llm` / `graph_store` / `history_store` |
| graph memory | `MemoryGraph` entity/relation triples in the same JSON store |
| telemetry | `stats()`, `check_view()`, `audit_tail()`, `verify_audit()` |

---

## 3. How `add()` decides

1. Normalise messages (`str`, dict, or list of `{"role","content"}`).
2. Extract facts — rule pass (`rule_extract_facts`) or injected LLM
   (`extract_facts(..., llm=fn)`); first-person is rewritten to the actor
   (`"I like cricket"` → `"Alice likes cricket"`), small talk dropped.
3. For each fact, compare with scoped records (`0.5·cosine + 0.5·Jaccard`):

| condition | event |
|---|---|
| similarity ≥ `DEDUPE_THRESHOLD` (0.93) | **NONE** (dedupe) |
| negated fact matches a record (≥ 0.45) | **DELETE** target |
| same single-valued predicate, different object (`works_at`, `lives_in`) | **DELETE** old + **ADD** new |
| similarity ≥ `UPDATE_THRESHOLD` (0.72) | **UPDATE** target |
| otherwise | **ADD** |

`infer=False` stores the raw message text verbatim (mem0's "no extraction" mode).

Every operation appends a history event (`ADD` / `UPDATE` / `DELETE`, old/new
text, actor, role, timestamps) and, when graph memory is on, updates triples.

---

## 4. Scoping and filters

Scope keys: `user_id`, `agent_id`, `run_id`. At least one is required for
`add` / `search` / `get_all` / `delete_all` (raises `Mem0Error`, like mem0's
`ValueError`); `get_all` also accepts filters only.

Filters (metadata and record fields):

```python
{"AND": [{"tier": "gold"}, {"n": {"operator": "gte", "value": 5}}]}
{"OR":  [{"tier": "gold"}, {"status": "trial"}]}
{"NOT": {"tier": "gold"}}
{"$and": [{"user_id": "alice"}]}
{"key": "tier", "operator": "eq", "value": "gold"}      # explicit leaf
```

Operators: `eq`, `ne`, `gt`, `gte`, `lt`, `lte`, `in`, `nin`, `contains`,
`icontains`, `startswith`, `exists`. Respects `MAX_MEMORIES` (5,000) and
`MAX_HISTORY` (60 events per memory).

---

## 5. Search

`score = 0.7·cosine + 0.3·lexical` (lexical = token hit + coverage, with light
stemming so `likes`/`like` match). `threshold` (default 0.10) filters weak hits,
`rerank=True` weights lexical evidence more; identical texts are collapsed.

---

## 6. CLI / tool surface

```
mem0native check | stats | add <text> | search <query> | list | get <id>
mem0native update <id> :: <text> | delete <id> | delete_all | history <id>
mem0native users | graph <query> | config | demo | bench | audit | verify | reset
```

`delete_all` via the tool requires an explicit `user_id` (safety). The tool
never raises — it returns `❌ ...` text.

Tool name: `mem0_native`. Ops: `check, stats, add, search, list, get, update,
delete, delete_all, history, users, graph, config, demo, bench, audit, verify,
reset`. Params: `text, query, user_id, agent_id, run_id, memory_id, metadata
(JSON string/dict), limit, infer, collection`.

---

## 7. Verification

```bash
python -B tests/test_mem0_layer.py      # 234 tests
python -B -c "from brain.mem0_layer import demo; print(demo())"
```

- `demo()` — 11/11 checks: infer, search, dedupe, update, contradiction,
  infer=False, filters, history, scoping, graph, delete_all.
- Measured `bench(20)` on this machine (Windows, JSON-per-op persistence):
  ~46 ms/add, ~138 ms/search. I/O-bound; the store rewrites a single JSON file
  per mutation and appends to the hash-chained audit log.

---

## 8. Honest limits

- Embeddings are hashed lexical vectors, **not** semantic model embeddings —
  paraphrase recall is weaker than real mem0.
- Fact extraction without an injected LLM is regex/rule based (first-person
  rewrite, filler drop); it will not infer new facts like a model would.
- Graph extraction uses predicate patterns + capitalised entities, not an LLM
  or Neo4j; triples are intentionally shallow.
- Storage is one JSON file per collection (atomic replace). No SQLite, no
  vector index: search is a linear scan (fine up to the 5,000-memory cap, not
  a production-scale ANN).
- Async/background extraction (mem0's queue) is not ported; `add()` is
  synchronous.
