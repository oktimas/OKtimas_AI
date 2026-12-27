# MemOS Layer v1.0 — repo #8 (Apache-2.0)

**Source:** https://github.com/MemTensor/MemOS · **License:** Apache-2.0
(© 2025 MemTensor Research — `external/memos/LICENSE`, ORIGIN.md)
**Module:** `brain/memos_layer.py` · **Tool:** `memos` ·
**Tests:** `tests/test_memos_layer.py` (20 tests OK)

## Kya port kiya gaya

MemOS ka **memory operating system** model — cubes, scheduler, tiers, feedback:

| MemOS concept | Native function |
|---|---|
| Memory cube (KB with owner/visibility) | `create_cube()` / `list_cubes()` / `cube_info()` |
| `add(messages, writable_cube_ids, async_mode)` | `MemOS.add()` (sync ingest ya queued job) |
| `search(query, readable_cube_ids)` | `MemOS.search()` (hybrid, scoped) |
| `edit` / `delete` | `edit()` / `delete()` (dry-run + confirm) |
| Feedback & correction | `feedback()` — `replace` ya `supplement` |
| MemScheduler (async ingestion) | `add(async_mode="async")` → `drain()` / `scheduler_stats()` |
| L1 / L2 / L3 tiers | `_tier()` — trace / policy / world model |
| Multi-modal memory | `modality`: text / image / tool_trace / persona |
| Hybrid retrieval | shared `langmem_memory._score_rows` (BM25 + TF-IDF) |

**Isolation:** private cube sirf owner ke liye; `shared`/`public` par read allowed.
Cross-user write reject — fallback to user ka apna auto cube (`cube_<user>`).

## Commands

```
memos check | stats | cubes [user_id] | create_cube <name> [owner]
memos cube <cube_id>
memos add <text> [--cube CID] [--user UID] [--modality M] [--async]
memos search <query> [cube_id] [k]
memos context <query> [cube_id]
memos edit <id> <new-text> | memos feedback <id> <text>
memos forget <id> confirm=yes
memos schedule | memos drain [n] | memos export | memos audit [n]
```

## Python API

```python
from brain import memos_layer as m

mos = m.MemOS("hassan")
mos.create_cube("Work", "hassan", "work")
mos.add("I like strawberry", ["work"], "hassan")
mos.add("Always cite sources", ["work"], "hassan")       # -> L2 tier
print(mos.context("strawberry", ["work"], "hassan"))

mid = mos.search("strawberry", ["work"], "hassan")[0]["id"]
mos.feedback(mid, "actually replace with: I dislike strawberry")
mos.add("queued fact", ["work"], "hassan", async_mode="async")
print(mos.drain())
```

## Tool

```python
from brain.tool_registry import TOOLS
TOOLS["memos"]["func"]("add", text="Hassan prefers Roman Urdu",
                        cube_id="work", user_id="hassan")
TOOLS["memos"]["func"]("search", query="Roman Urdu", user_id="hassan")
```

## Config

| Env | Default |
|---|---|
| `OKTIMAS_MEMOS_STATE` | `brain/data/memos_state.json` |
| `OKTIMAS_MEMOS_AUDIT` | `brain/data/memos_audit.jsonl` |

## Safety

- Local-only, koi API key/network nahi (cloud API/port nahi aaya).
- `delete` dry-run + `confirm=yes`; cross-user edit/write reject.
- Caps: 100k chars/item, 10k memories, queue drain bounded.
- Redacted audit via `super_guard.AuditLog`.

## Limitations (honest)

- Neo4j/Qdrant graph+vector stack nahi — JSON state + lexical hybrid scoring.
- Tier assignment deterministic cue-based hai, LLM-based nahi.
- `MemScheduler` in-process queue hai (real async workers/APScheduler nahi).
- Multimodal sirf metadata field hai — image/audio processing nahi.

## Verification

```
stub-runner se tests.test_memos_layer -> 20/20 OK
python -B -m py_compile brain/memos_layer.py brain/tool_registry.py -> OK
```

(OneDrive provider offline hone ki wajah se stub-runner use kiya gaya —
detail `docs/REPO_54_INTEGRATION_TRACKER.md` mein.)
