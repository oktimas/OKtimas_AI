# Memory Agent Layer v1.0 — repo #7 (MIT)

**Source:** https://github.com/langchain-ai/memory-agent · **License:** MIT
(Copyright 2024 LangChain — `external/memory_agent/LICENSE`, ORIGIN.md)
**Module:** `brain/memory_agent_layer.py` · **Tool:** `memory_agent` ·
**Tests:** `tests/test_memory_agent_layer.py` (23 tests OK)

## Kya port kiya gaya

Upstream ke ReAct memory agent ka poora flow — LLM ke bina, offline:

```
user message
   -> call_model: scoped memories retrieve karo, <memories> prompt banao
   -> tool_calls?  no  -> END
                   yes -> store_memory: upsert_memory() chalao, tool result
   -> call_model (confirmation ke sath) -> END
```

| Upstream | Native |
|---|---|
| `Context(user_id, model, system_prompt)` | same (env fallback) |
| `State(messages)` | same |
| `upsert_memory(content, context, memory_id)` | create / dedupe-update / correction-update |
| `("memories", user_id)` namespace | `memories/<user>` |
| `store.asearch()` | `search_memories()` (BM25+TF-IDF reuse) |
| `<memories>` prompt block | `memory_context()` |
| `call_model`/`store_memory`/`route_message` | same + `run_graph()` |
| LLM `bind_tools` | injectable `responder` + `_tool_spec()` |

**Upsert semantics:** correction = UPDATE (existing `memory_id` se), near-duplicate
(Jaccard ≥ 0.8) = UPDATE, naya fact = create. Do duplicate memories nahi banti.

## Commands

```
memoryagent check | stats | users | list [user_id] | get <id>
memoryagent save <content> [--user UID] [--context CTX] [--id ID]
memoryagent search <query> [user_id] [limit]
memoryagent context <query> [user_id]
memoryagent chat <message> [user_id]       # graph run
memoryagent graph                          # nodes/edges/tools
memoryagent forget <id> confirm=yes | audit [n]
```

## Tool / Python API

```python
from brain.tool_registry import TOOLS
TOOLS["memory_agent"]["func"]("save", text="Hassan prefers Roman Urdu",
                              user_id="hassan", context="chat")
TOOLS["memory_agent"]["func"]("context", query="Roman Urdu", user_id="hassan")

from brain import memory_agent_layer as ma
st = ma.run_graph([{"role": "user",
                    "content": "Remember that I prefer dark mode."}],
                  ma.Context(user_id="ali"))
print([m["role"] for m in st.messages])  # user, assistant, tool, assistant
```

Custom LLM/agent lagaane ke liye `run_graph(..., responder=fn)` — `fn(state, ctx,
system_prompt, tools)` dict return kare (`{"text": ...}` ya `{"tool_calls": [...]}`).

## Config

| Env | Default |
|---|---|
| `OKTIMAS_MEMORY_AGENT_STATE` | `brain/data/memory_agent_state.json` |
| `OKTIMAS_MEMORY_AGENT_AUDIT` | `brain/data/memory_agent_audit.jsonl` |
| `USER_ID` / `MODEL` / `SYSTEM_PROMPT` | Context defaults (upstream env parity) |

## Safety

- Local-only, no API key, stdlib-only.
- `forget` = dry-run + `confirm=yes`; cross-user update reject; slug-safe user ids.
- Caps: 50k chars/item, 5000 memories, 8 graph turns.
- Redacted audit via `super_guard.AuditLog`.

## Limitations

- Default responder deterministic cue-regex hai — asli LLM reasoning nahi;
  real model ke liye `responder` inject karein.
- Upstream LangGraph Store protocol (async Postgres) nahi — JSON store.
- `run_graph` bounded (MAX_TURNS=8) to avoid loops.

## Recovery note (honest)

Is integration ke dauran OneDrive cloud-provider offline hone ki wajah se
`brain/tool_registry.py` 0 bytes ho gaya. File ko sab se complete recoverable
git blob se restore kiya gaya aur 3 naye tools dobara register kiye gaye. Kuch
purane uncommitted registry edits recover nahi ho sake — tracker mein note hai.

## Verification

```
python -B <stub-runner> tests/test_memory_agent_layer.py   # 23/23 OK
python -B -m py_compile brain/memory_agent_layer.py brain/tool_registry.py
```
