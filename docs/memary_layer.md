# Memary Layer v1.0 — repo #10 (MIT)

**Source:** https://github.com/kingjulio8238/Memary · **License:** MIT
(© 2024 kingjulio8238 — `external/memary/LICENSE`, ORIGIN.md)
**Module:** `brain/memary_layer.py` · **Tool:** `memary` ·
**Tests:** `tests/test_memary_layer.py` (20 tests OK)

## Kya port kiya gaya

Memary ka **human-like memory model** — breadth + depth + knowledge graph:

| Memary concept | Native |
|---|---|
| Memory Stream (all entities + timestamps) | `add_memory()` / `get_memory()` / `timeline()` |
| Entity Knowledge Store (frequency + recency) | `entity_store()` — relevance = 0.6·count + 0.4·recency |
| Knowledge Graph | `kg_add()` — entities + relations (JSON nodes/edges) |
| Recursive retrieval (key entities → depth≤2 subgraph) | `recursive_retrieval()` (token-expanded seeds) |
| Multi-hop reasoning | `multi_hop()` — multiple subgraphs join |
| KG writeback | `query()` ke baad auto `kg_add()` |
| Context window (response + entities + summarized chat) | `context()` / `summarize()` |
| Personas / Rewind | `set_persona()` / `rewind()` |

## Commands

```
memary check | stats | stream [n] | entities [n] | themes | timeline [n]
memary kg [n] | recursive <query> | multihop <q1>,<q2>
memary add <text> | memary query <text> | memary context <text> [n]
memary summarize [n] | memary persona system|user <text>
memary rewind [n] | memary audit [n]
```

## Python API

```python
from brain import memary_layer as m

m.add_memory(["Marie Curie", "Warsaw", "Marie Curie"], "chat")
print(m.entity_store(5))                    # count + recency ranked
m.kg_add("Marie Curie was born in Warsaw and worked in Paris.")
print(m.recursive_retrieval("Marie Curie Warsaw")["context"])
print(m.multi_hop(["Marie Curie", "Paris"])["edges"])

r = m.query("Hassan prefers Roman Urdu.")   # stream + KG writeback + rewind
print(r["answer"], m.rewind(2), m.summarize())
m.set_persona("user", "Hassan likes short answers")
```

## Tool

```python
from brain.tool_registry import TOOLS
TOOLS["memary"]["func"]("query", text="Neural networks help agents")
TOOLS["memary"]["func"]("entities", limit=5)
```

## Config

| Env | Default |
|---|---|
| `OKTIMAS_MEMARY_STATE` | `brain/data/memary_state.json` |
| `OKTIMAS_MEMARY_AUDIT` | `brain/data/memary_audit.jsonl` |

## Safety

- Local-only, koi API key/network nahi.
- Caps: 100k chars/query, 20k stream items, 500 chats, 5k edges.
- Redacted audit via `super_guard.AuditLog`.

## Limitations (honest)

- Entity/relation extraction deterministic (LLM nahi) — nuance limited.
- Graph JSON hai, FalkorDB/Neo4j protocol nahi.
- "Rewind" chat log hai; point-in-time state snapshots nahi.
- Agent response template-based hai (real LLM nahi).

## Verification

```
stub-runner se tests.test_memary_layer -> 20/20 OK
py_compile OK · tool `memary` registry mein registered
```
