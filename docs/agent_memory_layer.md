# Agent Memory Server Layer v1.0 — repo #12 (Apache-2.0)

**Source:** https://github.com/redis/agent-memory-server · **License:** Apache-2.0
(© 2023 Metal Technologies / © 2025 Redis — `external/redis_agent_memory/LICENSE`,
ORIGIN.md)
**Module:** `brain/agent_memory_layer.py` · **Tool:** `agent_memory` ·
**Tests:** `tests/test_agent_memory_layer.py` (19 tests OK)

## Kya port kiya gaya

Redis ke validated **do-tier memory model** ka stdlib-only port:

| Upstream | Native |
|---|---|
| Session (working) memory | `conversation(owner, session_id).user()/assistant()` |
| Long-term memory | `create_long_term_memory()` with `memory_type` (fact/preference/event/summary) |
| Background extraction | queue + `extract()` / `drain()` (Supermemory extractor reuse) |
| Vector search + metadata filters | `search_long_term_memory(text, user, limit, memory_type, metadata)` |
| `recall().as_prompt()` | `RecallResult.as_prompt()` |
| Owner/session scoping | `session_key = owner/session` |
| REST/MCP/client | tool bridge + command dispatcher |

**Flow:** messages session tier mein jate hain → extraction job queue → `drain()`
facts ko long-term tier mein moves karta hai → `recall()` se prompt block.

## Commands

```
agentmem check | stats | sessions [owner] | messages <owner> <sid>
agentmem say <owner> <sid> <text> | extract | drain [n]
agentmem add <owner> <text> [type] | search <query> [owner] [limit]
agentmem recall <query> [owner] | update <id> <text>
agentmem forget <id> confirm=yes | clear_session <owner> <sid> | audit [n]
```

## Python API

```python
from brain import agent_memory_layer as a
srv = a.AgentMemoryServer()

c = srv.conversation("hassan", "travel")
c.user("I am visiting Tokyo next month. I am vegetarian and prefer spicy food.")
c.assistant("Noted your preferences.")
srv.drain()  # background extraction -> long-term
print(srv.recall("dietary preferences", "hassan").as_prompt())

srv.create_long_term_memory([
    {"text": "User prefers morning meetings", "user_id": "ali",
     "memory_type": "preference"}])
print(srv.search_long_term_memory("meetings", "ali",
                                   memory_type="preference"))
```

## Tool

```python
from brain.tool_registry import TOOLS
TOOLS["agent_memory"]["func"]("say", text="I like tea", owner="hassan")
TOOLS["agent_memory"]["func"]("drain")
TOOLS["agent_memory"]["func"]("recall_prompt", text="tea", owner="hassan")
```

## Config

| Env | Default |
|---|---|
| `OKTIMAS_AGENT_MEMORY_STATE` | `brain/data/agent_memory_state.json` |
| `OKTIMAS_AGENT_MEMORY_AUDIT` | `brain/data/agent_memory_audit.jsonl` |

## Safety

- Local-only, no Redis/API key/network.
- `forget` dry-run + confirm; session bounded at 1000 messages, long-term 10k.
- Redacted audit via `super_guard.AuditLog`.

## Limitations (honest)

- In-process queue hai, real background workers/Docket nahi.
- Lexical hybrid scoring (TF-IDF/BM25), true vector embeddings nahi.
- Upstream repo deprecated hai — maintained successor (Redis Iris) nahi aaya.

## Verification

```
stub-runner se tests.test_agent_memory_layer -> 19/19 OK
tool `agent_memory` registered, master-brain route present
```
