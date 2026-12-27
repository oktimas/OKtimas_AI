# LangMem Layer v1.0 — repo #6 (MIT)

**Source:** https://github.com/langchain-ai/langmem · **License:** MIT
(Copyright 2025 LangChain — verbatim `external/langmem/LICENSE`,
changes in `external/langmem/ORIGIN.md`)
**Native module:** `brain/langmem_memory.py` · **Tool:** `langmem` ·
**Tests:** `tests/test_langmem_memory.py` (19 tests OK)

## Kya adopt kiya gaya

LangMem ka **memory model aur API shape** — LLM-heavy upstream stack ke bina:

| LangMem concept | OKtimas function |
|---|---|
| semantic memory (facts/preferences) | `add_memory(text, "semantic", ns)` |
| procedural memory (rules/how-to) | `add_memory(text, "procedural", ns)` |
| episodic memory (events) | `add_memory(text, "episodic", ns)` |
| `create_manage_memory_tool(ns)` | tool factory + callable (`create/update/delete/list`) |
| `create_search_memory_tool(ns)` | tool factory + callable (scoped search) |
| hot-path injection | `hot_path_context(query, ns)` |
| background manager | `extract_from_conversation()` + `consolidate()` |
| prompt/behavior refinement | `reflect(feedback)` → rule ya fact |
| LangGraph BaseStore namespace | slash-separated slug namespace (`agent/ali`) |

**Retrieval:** `search_memory` Cognee ke `_bm25` / `_cosine` helpers ko reuse
karta hai (duplicate math nahi) + `uses` count se chhota boost.

## Commands (master brain)

```
langmem check | stats | namespaces
langmem list [kind] [ns]
langmem add <text> [--kind semantic|procedural|episodic] [--ns namespace]
langmem get <id> | langmem update <id> <text>
langmem delete <id>            # DRY-RUN; confirm=yes chahiye
langmem search <query> [ns] [k]
langmem context <query> [ns]   # agent prompt mein inject karne ke liye
langmem extract <text-or-json> [ns]
langmem consolidate [ns]       # dedupe + reinforce + episode -> lesson
langmem reflect <feedback> [ns]
langmem tools [ns]             # generated tool specs
langmem audit [n]
```

## Tool bridge

```python
from brain.tool_registry import TOOLS
TOOLS["langmem"]["func"]("add", text="Hassan prefers Roman Urdu",
                          kind="semantic", namespace="user/hassan")
TOOLS["langmem"]["func"]("search", query="Roman Urdu", namespace="user/hassan")
```

Params: `op, text, kind, namespace, query, limit, memory_id, confirm`.
Bridge hamesha string return karta hai — raise nahi karta.

## Agent tool factories (LangMem hot path)

```python
from brain.langmem_memory import (
    create_manage_memory_tool, create_search_memory_tool)

manage = create_manage_memory_tool("agent/ali")
manage["callable"]("create", text="Always cite sources", kind="procedural")
search = create_search_memory_tool("agent/ali")
print(search["callable"]("cite sources"))
```

## Python API

```python
from brain import langmem_memory as lm

lm.add_memory("Hassan prefers Roman Urdu", "semantic", "user/hassan")
lm.extract_from_conversation([
    {"role": "user", "content": "Remember that I prefer dark mode."},
    {"role": "user", "content": "Never store API keys in chat."},
], namespace="agent/ali")
print(lm.hot_path_context("dark mode", "agent/ali"))
lm.reflect("Always verify before answering.", "agent/ali")
lm.consolidate("agent/ali")
```

## Config

| Env | Default | Purpose |
|---|---|---|
| `OKTIMAS_LANGMEM_STATE` | `brain/data/langmem_state.json` | memory store (atomic `.tmp` + `os.replace`) |
| `OKTIMAS_LANGMEM_AUDIT` | `brain/data/langmem_audit.jsonl` | redacted audit (`super_guard.AuditLog`) |

## Safety

- Local-only, koi API key/network nahi.
- `delete` tool bridge par **dry-run + confirm=yes**; seedhe API par audited.
- Namespaces slug-safe (`..` reject), caps: 100k chars/item, 5000 memories.
- Koi naya dependency / DB nahi — existing Cognee math + guard reuse.

## Limitations (honest)

- Upstream extraction LLM se hoti hai; yahan **deterministic cue regex** hai —
  complex/ambiguous conversations se kam facts niklenge.
- `consolidate` simple token-set dedupe + episode digest hai, true embedding
  clustering nahi.
- LangGraph store (async Postgres) ka native protocol nahi aaya — JSON store
  hai. Bahar ke LangGraph agents se direct interoperibility nahi.
- `reflect` prompt optimization nahi, sirf durable rule/lesson store hai.

## Verification

```
python -B -m unittest tests.test_langmem_memory -v   # 19/19 OK
```
