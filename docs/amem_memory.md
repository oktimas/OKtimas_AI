# A-MEM Layer v1.0 — repo #9 (MIT)

**Source:** https://github.com/agiresearch/A-mem · **License:** MIT
(© 2025 AGI Research — `external/amem/LICENSE`, ORIGIN.md)
**Module:** `brain/amem_memory.py` · **Tool:** `amem` ·
**Tests:** `tests/test_amem_memory.py` (18 tests OK)

## Kya port kiya gaya

A-MEM ka **Zettelkasten-style agentic memory** — notes, links aur evolution:

| A-MEM | Native |
|---|---|
| Structured note attributes | `Note`: content / tags / keywords / context / category / timestamp / links |
| `add_note(content, tags, category, timestamp)` | deterministic keywords + auto context + links |
| Automatic linking | token-Jaccard similarity se related notes se bidirectional links |
| Memory evolution | naya note aate hi neighbours ke tags/context enrich; + explicit `evolve()` |
| `read` / `update` / `delete` | same API (delete = dry-run + confirm) |
| `search_agentic(query, k)` | hybrid BM25+TF-IDF + one-hop link boost |
| ChromaDB + LLM | shared retrieval math, deterministic generation (offline) |

## Commands

```
amem check | stats
amem add <text> [tags-csv] [category]
amem read <id> | amem search <query> [k]
amem update <id> <text> | amem evolve [id]
amem links [id] | amem graph
amem forget <id> confirm=yes | amem audit [n]
```

## Python API

```python
from brain import amem_memory as a
sysm = a.AgenticMemorySystem()

r1 = sysm.add_note("Deep learning neural networks", ["ml", "research"], "Study")
r2 = sysm.add_note("Machine learning notes about neural networks", ["ai"], "Work")
print(r2["links"])          # ['n00000001']  (auto link)
print(sysm.search_agentic("neural networks", 3))
print(sysm.evolve())        # explicit evolution pass
print(sysm.graph(10))       # nodes + edges
```

## Tool

```python
from brain.tool_registry import TOOLS
TOOLS["amem"]["func"]("add", text="Hassan prefers Roman Urdu", tags="user,urdu")
TOOLS["amem"]["func"]("search", text="Roman Urdu", k=3)
```

## Config

| Env | Default |
|---|---|
| `OKTIMAS_AMEM_STATE` | `brain/data/amem_state.json` |
| `OKTIMAS_AMEM_AUDIT` | `brain/data/amem_audit.jsonl` |

## Safety

- Local-only, koi API key/network nahi.
- `delete` dry-run + `confirm=yes`; caps: 100k chars/note, 10k notes, 8 links/note.
- Redacted audit via `super_guard.AuditLog`.

## Limitations (honest)

- Note generation/evolution deterministic hai (LLM nahi) — nuanced context
  upstream jaisa nahi.
- Linking token overlap par based hai, true semantic embeddings nahi.
- ChromaDB persistence nahi — JSON state.

## Verification

```
stub-runner se tests.test_amem_memory -> 18/18 OK
py_compile OK · tool `amem` registry mein registered
```
