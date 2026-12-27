# Hermes plugins integration — 42-evey/hermes-plugins

**Date:** 2026-12-25
**Upstream:** https://github.com/42-evey/hermes-plugins
**License:** MIT (Copyright (c) 2026 Evey, https://evey.cc) — notice kept at
`integrations/hermes-plugins/LICENSE`; upstream README/CONTRIBUTING/SECURITY
kept alongside.
**Content:** 33 plugins (63 registered tools) + 6 workflow skills.

## What was integrated

| Piece | Where |
|---|---|
| 33 plugins (vendored, MIT) | `integrations/hermes-plugins/plugins/evey-*/` |
| Static manifest (33 plugins, 63 tools, 6 skills) | `integrations/hermes-plugins/manifest.json` (built by `scripts/build_hermes_plugins_manifest.py`) |
| 6 bundled skills | `skills/verify-before-done/`, `skills/plan-before-building/`, `skills/review-feedback/`, `skills/delegation-brief/`, `skills/work-ledger/`, `skills/safe-cleanup/` — auto-discovered by `brain/skill_hub.py` |
| Native bridge | `brain/hermes_plugins_integration.py` |
| Host compat shim | `integrations/hermes-plugins/compat_src/agent/plugin_llm.py` (`PluginLlmTrustError` only) |
| Gateway tool | `hermes_plugins` in `brain/tool_registry.py` |
| 63 individual tools | registered in `brain/tool_registry.py` under their upstream names (`evey_goals`, `council_decide`, `schedule_add`, `web_research`, …) — 0 collisions with existing OKTIMAS tools |
| Tests | `tests/test_hermes_plugins_integration.py` (14 tests) |
| Full upstream clone (reference) | `external/hermes-plugins/src/` (gitignored) |

## How the bridge works

* **Lazy loading** — the registry reads only the static manifest at import
  (fast); a plugin's `__init__.py` is imported on first tool call and cached
  (full 33-plugin load ≈ 5.5 s, single plugin ≈ 0.03 s; `evey-mqtt` ≈ 1.4 s
  because it imports paho).
* **Host context** — `HermesCompatContext` implements what plugins use:
  `register_tool(name, toolset, schema, handler)` and `ctx.llm.complete(...)`.
  `ctx.llm` routes to OKTIMAS's existing `brain.universal_llm` router by
  default (no new keys), returns Hermes-shaped `result.text`, `result.model`,
  `result.usage.total_tokens`. A custom backend can be installed with
  `configure_llm(fn)`.
* **Project-local state** — `HERMES_HOME` defaults to `data/hermes_home`
  (gitignored). Plugins that hardcode `~/.hermes` get their module-level
  Path/str constants rewritten to the project home before `register()` runs
  (e.g. `scheduler`, `delegation-score`, `session-guard`, `telemetry`,
  `habits`, `proactive`, `moltbook`, `watchdog`) — verified: nothing lands in
  the user's real `~/.hermes`.
* **Cross-plugin imports** — `evey-telemetry` is pre-loaded through the bridge
  (path-rewritten) before other plugins so `import_module("evey-telemetry")`
  in `evey-delegate-model` gets the project-local instance.
* **Safety gate** — every plugin execution requires `approved=True` (Tier 2):
  plugins can read/write local state, call LLMs (external providers via
  universal_llm) or call external services (Langfuse, SearXNG, GitHub, Qdrant,
  ntfy, MQTT, Moltbook, crypto RPC, etc.). Unknown arguments are rejected
  honestly. Metadata ops on `hermes_plugins` (`info`, `plugins`, `tools`,
  `tool`, `skills`, `reload`) need no approval.

## Tool surface

**Gateway:** `hermes_plugins(op, name, payload, approved)`

| op | purpose |
|---|---|
| `info` | counts, upstream, license, skills, hermes_home, loaded plugins |
| `plugins` | all 33 plugin metadata rows |
| `tools` | all 63 tool names + plugin + params + required |
| `tool` | full schema/description for one tool (`name`) |
| `skills` | bundled skill list + installed paths |
| `call` | run a plugin tool (`name`, JSON `payload`, `approved=true`) |
| `reload` | clear the plugin load cache |

**Individual tools (63, upstream names):**
`evey_goals`, `council_decide`, `reflect_on_output`, `validate_output`,
`delegate_with_model`, `delegate_parallel`, `cached_delegate`,
`autonomous_decide/plan/reflect`, `claude_bridge_task/message/check`,
`cost_check/set_budget/analytics`, `delegation_log/stats`, `daily_digest`,
`email_screen`, `github_status/github_pr_status`, `habits_log/insights`,
`update_identity`, `learn_from_interaction/apply_learnings`,
`memory_score/memory_decay`, `consolidate_daily_memory`,
`moltbook_heartbeat/reply/post`, `mqtt_subscribe/publish_event/status`,
`news_scan`, `proactive_nudge/budget`, `web_research/research_extract/save_finding`,
`knowledge_search/stats`, `secure_read/secure_search/sandbox_list`,
`schedule_add/list/remove`, `session_checkpoint/restore`, `status_check`,
`telegram_card/status`, `telemetry_query`, `watchdog_heartbeat/status`,
`verify_url/repo/endpoint/dns`, `wallet_check`.

Example calls:

```
hermes_plugins op=call name=evey_goals payload='{"action":"add","goal":"Ship wave 5"}' approved=true
evey_goals action=add goal="Ship wave 5" approved=true
evey_goals action=list approved=true
council_decide question="Should we use option A?" approved=true
hermes_plugins op=tools
```

## Verification (measured 2026-12-25)

* `python -X utf8 -m unittest tests.test_hermes_plugins_integration -v` →
  **14/14 PASS**
  - manifest: 33 plugins / 63 tools / 6 skills / 0 build failures, MIT
  - skills installed + `skill_hub.search("verify before done")` → `verify-before-done`,
    `skill_hub.search("safe cleanup")` → `safe-cleanup`
  - registry: all 63 tools present with `approved` param, gateway present,
    `run_tool("evey_goals", action="list")` blocked without approval
  - real plugin runs in isolated home: goals add/list/complete, scheduler
    add/list/remove, session checkpoint/restore (path redirected to project
    home), delegation_log → delegation_stats, telemetry event file in project
    home
  - `ctx.llm` bridge: fake backend called ≥4 times by `council_decide` (3
    roles + judge) → status success + synthesized answer
  - gateway call executes; unsupported args rejected
* Manifest build: `python -X utf8 scripts/build_hermes_plugins_manifest.py`
  → `plugins=33 tools=63 skills=6 failures=0`.

## Limitations / notes

* Some plugins expect Hermes runtime services not present in OKTIMAS:
  `cached_delegate` imports `agent.plugin_llm` (shimmed for the exception class,
  but it also imports Hermes `agent` helpers at call time — it reports
  `No module named 'agent'`), `evey-mqtt` needs `paho-mqtt` installed,
  `evey-github`/`evey-research`/`evey-news`/`evey-wallet`/`evey-cost-guard`/
  `evey-digest`/`evey-status`/`evey-rag`/`evey-memory-consolidate`/`evey-moltbook`
  need their documented env vars (GITHUB_OWNER, SEARXNG_URL, MQTT_HOST,
  LANGFUSE_*, QDRANT_URL, …); without them the tool returns its own honest
  error message.
* `evey-research.save_finding` builds its knowledge path inline with
  `~/.hermes/knowledge` (not redirected) — documented upstream behaviour.
* LLM-backed plugins use OKTIMAS `universal_llm` by default; that sends the
  plugin's prompt to OKTIMAS's configured providers. Approval-gated.
* Plugin licenses: MIT; skills adapted by upstream from `obra/superpowers`
  (MIT) — attribution preserved in upstream README, kept in
  `integrations/hermes-plugins/README.md`.
* The `evey-delegation-score` plugin uses deprecated `datetime.utcnow()`
  (Python 3.15 DeprecationWarning) — upstream code kept unmodified.

## Storage / clone

* Vendored plugins (tracked): `integrations/hermes-plugins/plugins/`
* Skills (tracked): `skills/<name>/`
* Runtime state (gitignored): `data/hermes_home/`
* Full clone: `external/hermes-plugins/src/`
* T: tarball copy queued for `T:/OKTIMAS_REPOS_STANDALONE/` when TeraBox mount
  is back (T: was unmounted on 2026-12-25).

*— 2026-12-25. ALLAH hamare saath hai.*
