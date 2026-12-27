# Supermemory Layer v1.0 — repo #11 (MIT)

**Source:** https://github.com/supermemoryai/supermemory · **License:** MIT
(© 2025 supermemory — `external/supermemory/LICENSE`, ORIGIN.md)
**Module:** `brain/supermemory_layer.py` · **Tool:** `supermemory` ·
**Tests:** `tests/test_supermemory_layer.py` (18 tests OK)

## Kya port kiya gaya

Supermemory ka **memory + context engine** — facts, profiles, hybrid search, forgetting:

| Upstream | Native |
|---|---|
| `add(content, containerTag)` | `add()` — deterministic fact extraction + storage |
| `profile(containerTag, q)` | `profile()` — `{static: [], dynamic: [], searchResults: []}` |
| Hybrid / memories / documents search | `search(q, container, mode)` |
| Document RAG store | `add_document()` / `documents()` |
| Contradiction resolution | negation -> old fact `superseded = True` |
| Automatic forgetting | `expire()` — past-dated temporal facts |
| MCP `memory`/`recall`/`context` | tool ops `add`/`search`/`context` |
| Container tags | slug-safe project namespaces |
| Settings | `settings()` — extraction / auto_forget / window |

## Commands

```
supermemory check | stats | add <text> [container]
supermemory profile [container] [q] | supermemory context [container] [q]
supermemory search <query> [container] [mode]
supermemory documents [container] | supermemory expire
supermemory forget <id> confirm=yes | supermemory settings | supermemory audit [n]
```

## Python API

```python
from brain import supermemory_layer as s
cli = s.Supermemory()

cli.add("I love TypeScript and prefer functional patterns", "user_123")
cli.add("My name is Hassan. I live in Karachi.", "user_123")
cli.add("I don't like TypeScript anymore", "user_123")  # supersedes old fact

p = cli.profile("user_123")
print(p["profile"]["static"], p["profile"]["dynamic"])
print(cli.context("user_123"))

cli.add_document("Deployment guide with docker", "user_123", "Deploy")
print(cli.search("deployment", "user_123", "hybrid"))
print(cli.expire())
```

## Tool

```python
from brain.tool_registry import TOOLS
TOOLS["supermemory"]["func"]("add", text="My name is Hassan", container="user_1")
TOOLS["supermemory"]["func"]("profile", container="user_1")
```

## Config

| Env | Default |
|---|---|
| `OKTIMAS_SUPERMEMORY_STATE` | `brain/data/supermemory_state.json` |
| `OKTIMAS_SUPERMEMORY_AUDIT` | `brain/data/supermemory_audit.jsonl` |

## Safety

- Local-only, koi API key/network nahi.
- `forget` dry-run + `confirm=yes`; caps: 200k chars, 10k items.
- Redacted audit via `super_guard.AuditLog`.

## Limitations (honest)

- Fact extraction deterministic cue-regex hai — LLM extraction jaisa nuanced nahi.
- Contradiction resolution token-overlap par hai; complex reasoning limited.
- Cloud connectors (Drive/Gmail/Notion) aur hosted profile latency nahi aaye.
- "Static" classify timestamp window par hai, true long-term modeling nahi.

## Verification

```
stub-runner se tests.test_supermemory_layer -> 18/18 OK
py_compile OK · tool `supermemory` registry mein registered
```
