# Letta Memory Layer v1.0 — tiered memory (feature #54)

`brain/letta_memory.py` — MemGPT/Letta-style **tiered memory** jo agent khud
edit karta hai. Upstream: [letta-ai/letta](https://github.com/letta-ai/letta)
(**Apache-2.0**; LICENSE verbatim `external/letta/LICENSE`, provenance
`external/letta/ORIGIN.md`).

## Teen tiers

| Tier | Kya | Kahan | Limit |
|---|---|---|---|
| **Core** | Persona / human / project blocks — hamesha context mein | `brain/data/letta_core.json` | per-block chars (default 1500) |
| **Recall** | Poora message buffer, searchable + paginated | `brain/data/letta_recall.jsonl` | 2000 messages (auto-trim) |
| **Archival** | Unbounded long-term store | `brain/data/letta_archival.db` (`brain/memory` store reuse) | koi limit nahi |

## Commands (`letta ...` — master_brain route + tool #241 `letta`)

| Command | Kya karta hai |
|---|---|
| `letta check` | teeno tiers ka status + paths |
| `letta blocks` | core blocks list + fill % + ⚠️ FULL flag |
| `letta get <label>` | ek block ka JSON (value, limit, description) |
| `letta append <label> <text>` | Letta `core_memory_append` — limit cross ho to reject |
| `letta replace <label> |old|new|` | Letta `core_memory_replace` — exact substring |
| `letta set <label> <text>` | block value replace (poora) |
| `letta addblock <label> <text>` | naya custom block (limit 2000) |
| `letta recall [n]` | recent messages |
| `letta search <query> [page]` | recall search, paginated (`page 1/3`) |
| `letta archive add <text>` | archival insert |
| `letta archive search <query>` | archival search |
| `letta consolidate` | memory-pressure pass: bhare blocks → archival |
| `letta history [n]` | core edit history (before/after deltas) |

## Safety / privacy

- **Sab local:** `brain/data/` — koi network call nahi, koi key nahi.
- **Core overflow = hard reject** (Letta behaviour): silent truncation nahi.
  Error message remaining chars + `consolidate` hint deta hai.
- **Audit:** har core edit / archival insert / consolidate / reset ka
  redacted row (`brain/data/letta_audit.jsonl`, super_guard.AuditLog reuse).
- **Reset destructive hai:** `letta reset` pehle dry-run dikhata hai;
  confirm ke liye tool par `confirm="yes"` chahiye. Archival safe rehta hai.
- **History append-only:** `letta_core_history.jsonl` (keep 1000) — kaunsa
  edit kab hua, before/after ke sath.

## Env knobs

| Env | Default |
|---|---|
| `OKTIMAS_LETTA_CORE` | `brain/data/letta_core.json` |
| `OKTIMAS_LETTA_HISTORY` | `brain/data/letta_core_history.jsonl` |
| `OKTIMAS_LETTA_RECALL` | `brain/data/letta_recall.jsonl` |
| `OKTIMAS_LETTA_ARCHIVAL_DB` | `brain/data/letta_archival.db` |
| `OKTIMAS_LETTA_AUDIT_LOG` | `brain/data/letta_audit.jsonl` |

## Python API (LLM loop ke liye)

```python
from brain.letta_memory import LettaMemory

mem = LettaMemory()
mem.core.append("project", "naya milestone: letta memory DONE")
mem.recall.append("user", "kya haal hai")
mem.archival.insert("Hassan ko purple neon glass UI pasand hai", tags=["ui"])
mem.consolidate(summarizer=my_llm_summary)   # optional
print(mem.context_window())                  # model ko ye dikhta hai
```

## Tests

`tests/test_letta_memory.py` — **84 offline tests**: core defaults/persistence/
append-replace-set-clear-overflow, custom blocks (label validation, duplicates),
history + audit rows, recall append/recent/meta/search (AND terms, case,
pagination, clamp, clear, keep cap), archival insert/search/count/tags/empty,
consolidation (threshold, marker, newest-kept, limit-safe, summarizer inject,
summarizer failure, short-block skip), facade stats/context, views, tool ops
(dry-run + confirmed reset, unknown op, never raises), dispatcher routes.

## Limitations (honest)

- Archival **search** LIKE-term based hai (semantic/embedding nahi) — vector
  search chahiye to `brain/memory/retriever.py` + FAISS layer wire karo.
- `consolidate()` ka default summarizer deterministic hai (LLM nahi):
  purani lines archival mein jati hain, block mein marker + latest lines.
  LLM summary ke liye `summarizer=` inject karo (default OFF = no network,
  no cost).
- Letta ka **server** (REST API, multi-agent, Postgres) nahi aaya —
  sirf in-process memory tier + tools. Server deployment approval-gated
  alag step hai.
