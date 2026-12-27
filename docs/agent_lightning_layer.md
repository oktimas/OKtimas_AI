# Agent Lightning Layer (OKTIMAS native)

- **Source inspiration:** https://github.com/microsoft/agent-lightning (Microsoft)
- **License:** MIT (verified from upstream LICENSE). Upstream code copied nahi kiya gaya; ye OKTIMAS-native lightweight pattern implementation hai.
- **Integrated:** 2026-12-05 (batch #41-60, repo #55)

## Purpose
Agent Lightning ka core idea: agent runs ko rollout/trace form mein capture karo, reward score do, aur data ko training/eval loop ke liye export karo. Ye layer OKTIMAS mein offline, stdlib-only tracing substrate deti hai.

## OKTIMAS files
- `brain/agent_lightning_layer.py`
- `tests/test_agent_lightning_layer.py`
- `docs/agent_lightning_layer.md`
- Wiring: `brain/tool_registry.py` (`agl`), `brain/master_brain.py` (`^agl\b`)

## Commands
- `agl check`
- `agl start <name>`
- `agl span <rollout> :: <event>`
- `agl reward <rollout> <score> [reason]`
- `agl end <rollout>`
- `agl show <rollout>`
- `agl export <path>`
- `agl history [n]`
- `agl audit [n]`

## Tool
`agl(op=...)` where `op` is `check|start|span|reward|end|show|export|history|audit`.

## Data / audit
- State: `brain/data/agent_lightning_state.json` (override: `OKTIMAS_AGL_STATE`)
- Audit: `brain/data/agent_lightning_audit.jsonl` (override: `OKTIMAS_AGL_AUDIT`)

## Notes / limitations
- Ye full RL/training server nahi; lightweight local rollout trace + reward + JSONL export layer hai.
- External trainer/APO/VERL integration intentionally nahi jori (no hidden deps/network). Exported JSONL ko baad mein training pipeline consume kar sakti hai.
- State bounded rakha jata hai (recent runs/rollouts).
