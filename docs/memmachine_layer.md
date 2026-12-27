# MemMachine Layer (OKTIMAS native)

- **Source inspiration:** https://github.com/MemMachine/MemMachine
- **License:** Apache-2.0 (verified from upstream LICENSE). Upstream code copied nahi kiya gaya; ye OKTIMAS-native lightweight pattern implementation hai.
- **Integrated:** 2026-12-05 (batch #41-60, repo #60)

## Purpose
MemMachine ka core idea: agent ke liye unified memory layer (episodic + profile/semantic + working memory) jahan memories store/search/context-build ho saken. Ye layer OKTIMAS mein offline stdlib memory substrate deti hai.

## OKTIMAS files
- `brain/memmachine_layer.py`
- `tests/test_memmachine_layer.py`
- `docs/memmachine_layer.md`
- Wiring: `brain/tool_registry.py` (`mmem`), `brain/master_brain.py` (`^mmem\b|^memmachine\b`)

## Commands
- `mmem check`
- `mmem add <episodic|profile|working> :: <text>`
- `mmem search <query>`
- `mmem list [type]`
- `mmem forget <id>`
- `mmem context <query>`
- `mmem export <path>`
- `mmem history [n]`
- `mmem audit [n]`

## Tool
`mmem(op=...)` where `op` is `check|add|search|list|forget|context|export|history|audit`.

## Data / audit
- State: `brain/data/memmachine_state.json` (override: `OKTIMAS_MMEM_STATE`)
- Audit: `brain/data/memmachine_audit.jsonl` (override: `OKTIMAS_MMEM_AUDIT`)

## Notes / limitations
- Ye full MemMachine server/DB/graph product nahi; lightweight local memory pattern hai.
- Existing OKTIMAS memory systems (MemOS/LangMem/Graphiti/memory_layer) se alag namespace mein hai, duplicate nahi.
- Search keyword-based hai (offline deterministic); semantic/vector backend intentionally nahi jora.
- State bounded (items/runs caps).