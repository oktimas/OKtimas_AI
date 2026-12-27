# Standalone 5-repo native integration — 2026-12-25

Hassan's 5 standalone GitHub repos were integrated **one by one** into OKTIMAS
(native modules / skills / real services, registry tools, tests, docs,
licence notices), with duplicate check, clone, dependency merge and T:
storage handling.

## Summary table

| # | Repo | Licence | Native integration | Tools added | Tests |
|---:|---|---|---|---:|---:|
| 1 | `kenn-io/kata` | MIT | real kata v0.28.0 CLI + local issue ledger (`data/kata_home`, project `oktimas-tasks`, `.kata.toml`) | 1 (`kata`) | 7/7 |
| 2 | `daman-ovo-0404/tarot-skill` | MITNC-1.0 (MIT + NO CLAUDE) + separate artwork notice | real skill installed at `skills/tarot/` (skill_hub discoverable) + 78-card engine wrapper | 1 (`tarot`) | 13/13 (+21/21 upstream) |
| 3 | `Shmuma/ptan` | ⚠️ conflicting: LICENSE=MIT, setup.py/PyPI=GPL-v3 | licence-safe clean-room native RL toolkit (no upstream code copied) | 1 (`ptan`) | 15/15 |
| 4 | `42-evey/hermes-plugins` | MIT | 33 vendored plugins → 63 lazy tools + gateway + 6 skills in `skills/` | 64 (`<tool>` ×63 + `hermes_plugins`) | 14/14 |
| 5 | `NicholasGoh/fastapi-mcp-langgraph-template` | MIT | vendored template + native FastAPI service, MCP server, LangGraph agent/SQLite checkpoints, scaffold | 1 (`fastapi_mcp_langgraph`) | 11/11 |

**Total new integration tests: 60/60 PASS.** Registry: **+68 tools**
(38,851 → 38,919).

## Duplicate check (before integrating)

- None of the 5 slugs existed in `brain/data/empire_specs.json`,
  `empire_manifest.json` or `empire_canonical_slugs.json` (checked
  2026-12-25) — all 5 were new.
- Hermes plugin tool names (63) had **0 collisions** with OKTIMAS `TOOLS`
  (38,854 names at that point).
- Existing adapters previously written for similarly named repos (e.g.
  `brain/empire_*_hermes_*_integration.py`, `brain/hermes_desktop_integration.py`)
  are unrelated manifest adapters and were left untouched.

## Per-repo integration records

1. **kenn-io/kata** — `docs/KATA_INTEGRATION.md`
   - binary: `external/kata/kata.exe` (from official `kenn-kata==0.28.0`
     wheel, sha256 `cdd66879…b938e`), full source `external/kata/src/`
   - module: `brain/kata_integration.py`; `.kata.toml` at repo root; ledger
     `data/kata_home/kata.db`
   - ops: info, version, list, show, search, ready, next, init, create, claim,
     comment, close (writes gated by `approved=true`; close requires
     evidence e.g. `test:<cmd>`)
   - real lifecycle verified: init → create → list → show → search → claim →
     comment → close → status closed; 7/7 tests.

2. **daman-ovo-0404/tarot-skill** — `docs/TAROT_INTEGRATION.md`
   - `skills/tarot/` (SKILL.md, scripts/draw.py + self_draw.py + render.py,
     references, 78 artwork JPGs + manifest + ARTWORK.md, upstream tests,
     LICENSE, README) + `external/tarot-skill/src/` full clone
   - module: `brain/tarot_integration.py` loads the skill's own scripts;
     tool `tarot` (info, spreads, cards, draw, prepare, reveal, replay)
   - licence: code MITNC-1.0 (obligations kept: notice + Section 2 flow-down,
     no sublicensing to Anthropic/Affiliates); artwork only distributed inside
     the skill per ARTWORK.md; **not OSI-approved MIT** — documented honestly.
   - verified: upstream seed vector `draw_cards("three","事业",123,"night") ==
     ["女皇","太阳","星币七"]`, 6 spreads, visual deck hash check + spread_url,
     prepare/reveal/replay, skill_hub `search("tarot")` → `tarot`;
     13/13 + 21/21 upstream tests.

3. **Shmuma/ptan** — `docs/PTAN_INTEGRATION.md`
   - ⚠️ **licence conflict detected**: repo `LICENSE` = MIT, but `setup.py` and
     PyPI metadata = GPL-v3. Per OKTIMAS policy for GPL/ambiguous repos:
     **no upstream source copied/vendored**; clean-room OKTIMAS implementation
     `brain/ptan_integration.py` (attribution only), inspired by the documented
     public API concepts.
   - provides: selectors (argmax, epsilon-greedy, probability, ε schedule),
     discounted returns, vector returns, GAE, q-targets, ReplayBuffer,
     PrioritizedReplayBuffer (proportional + IS weights), ExperienceSource,
     optional torch DQNAgent / PolicyAgent / ActorCriticAgent / TargetNet /
     qlearning_batch.
   - tool `ptan` with 13 ops (JSON payload); stateful named buffers; 15/15
     tests (incl. hand-computed GAE, ring wrap, prioritised dominance, torch
     agents, registry call).
   - If Hassan later wants the real PyPI `ptan` package, that is a separate
     explicit licence decision.

4. **42-evey/hermes-plugins** — `docs/HERMES_PLUGINS_INTEGRATION.md`
   - vendored: `integrations/hermes-plugins/plugins/` (33 plugins),
     `manifest.json` (33 plugins / 63 tools / 6 skills, built by
     `scripts/build_hermes_plugins_manifest.py`), LICENSE/README etc.,
     compat shim `integrations/hermes-plugins/compat_src/agent/plugin_llm.py`;
     full clone `external/hermes-plugins/src/`.
   - skills installed: `skills/verify-before-done`, `plan-before-building`,
     `review-feedback`, `delegation-brief`, `work-ledger`, `safe-cleanup`
     (skill_hub verified).
   - bridge `brain/hermes_plugins_integration.py`: lazy plugin loading
     (import cost kept out of registry startup), Hermes-compatible ctx
     (`register_tool` + `llm.complete` → OKTIMAS `universal_llm` or custom
     backend), `~/.hermes` module path constants redirected to project-local
     `data/hermes_home` (verified nothing writes to real `~/.hermes`),
     telemetry preloaded through the bridge, cross-plugin import support.
   - tools: 63 individual lazy wrappers (upstream names, no collisions) +
     gateway `hermes_plugins` (info/plugins/tools/tool/skills/call/reload).
     **All plugin executions are Tier-2 approval-gated (`approved=true`)**.
   - verified in isolated home: goals CRUD, scheduler add/list/remove,
     session checkpoint/restore (redirected path), delegation log/stats,
     telemetry in project home, council_decide via fake LLM backend (≥4
     ctx.llm calls), bad args rejected; 14/14 tests.

5. **NicholasGoh/fastapi-mcp-langgraph-template** — `docs/FASTAPI_MCP_LANGGRAPH_INTEGRATION.md`
   - vendored template: `integrations/fastapi-mcp-langgraph-template/template/`
     (42 files, 15 python files compile clean); clone:
     `external/fastapi-mcp-langgraph/src/`.
   - native service `brain/fastapi_mcp_langgraph_integration.py`:
     - `create_app()` FastAPI: `/health`, `/`, `/v1/llms` (reads
       `brain/llm_health.json`, no keys), `/v1/mcps`,
       `/v1/mcps/local/tools`, `POST /v1/mcps/local/call`,
       `POST /v1/chat/agent`, `GET /v1/chat/agent/stream` (SSE),
       `GET/DELETE /v1/checkpoints` (DELETE needs `confirm=true`).
     - `create_mcp_server()` ported to installed `mcp` 2.x `MCPServer`
       (tool `add`, resource `greeting://{name}`).
     - `build_graph()` LangGraph StateGraph (agent ↔ ToolNode loop,
       `tools_condition`) + `SqliteSaver` checkpoints at
       `data/fml_checkpoints.sqlite3`; offline deterministic default LLM and
       injectable `llm(messages)` callable.
     - `scaffold(target)` approval-gated + path-guarded copy of the upstream
       template; `validate_template()` compiles all vendored .py.
   - verified: TestClient end-to-end (offline agent `"4 + 6"` → `Result: 10`
     with tool call, persistence on thread, SSE `done:true`, checkpoints
     list/clear) + scaffold safety; 11/11 tests.

## Files added / changed (our work)

**New brain modules**
- `brain/kata_integration.py`
- `brain/tarot_integration.py`
- `brain/ptan_integration.py`
- `brain/hermes_plugins_integration.py`
- `brain/fastapi_mcp_langgraph_integration.py`

**New tests**
- `tests/test_kata_integration.py` (7)
- `tests/test_tarot_integration.py` (13)
- `tests/test_ptan_integration.py` (15)
- `tests/test_hermes_plugins_integration.py` (14)
- `tests/test_fastapi_mcp_langgraph_integration.py` (11)

**New docs**
- `docs/KATA_INTEGRATION.md`
- `docs/TAROT_INTEGRATION.md`
- `docs/PTAN_INTEGRATION.md`
- `docs/HERMES_PLUGINS_INTEGRATION.md`
- `docs/FASTAPI_MCP_LANGGRAPH_INTEGRATION.md`
- `docs/STANDALONE_5REPOS_INTEGRATION_2026-12-25.md` (this record)

**Skills**
- `skills/tarot/` (new skill)
- `skills/verify-before-done/`, `skills/plan-before-building/`,
  `skills/review-feedback/`, `skills/delegation-brief/`, `skills/work-ledger/`,
  `skills/safe-cleanup/`

**Integrations / licences**
- `integrations/kata/` (LICENSE, LICENSE.kata)
- `integrations/tarot-skill-LICENSE.txt`
- `integrations/ptan/` (LICENSE.upstream, UPSTREAM_README.md)
- `integrations/hermes-plugins/` (plugins/, manifest.json, compat_src/,
  LICENSE, README, CONTRIBUTING, SECURITY)
- `integrations/fastapi-mcp-langgraph-template/template/`

**Clones (gitignored, local)**
- `external/kata/{kata.exe, src/}`
- `external/tarot-skill/src/`
- `external/ptan/src/`
- `external/hermes-plugins/src/`
- `external/fastapi-mcp-langgraph/src/`

**Scripts**
- `scripts/build_hermes_plugins_manifest.py`
- `scripts/store_standalone_5repos.py`
- `scripts/store_standalone_5repos_loop.py`

**Config / deps**
- `brain/tool_registry.py` — new native integration block (+68 tools)
- `.kata.toml` — root binding to kata project `oktimas-tasks`
- `requirements.txt` — `mcp>=2.0,<3` (resolved conflict with lock's
  `mcp==2.3.0`; our MCPServer bridge needs mcp 2.x), `kenn-kata==0.28.0`,
  notes for the other four integrations
- `requirements.lock.txt` — `kenn-kata==0.28.0` appended
- `repo_sync/standalone_2026_12_25/` — staged tarballs + manifest (sha256)
- `repo_sync/state/clone_standalone_5repos.json` — T: storage state

## Verification (measured 2026-12-25 / 2026-12-26)

| check | result |
|---|---|
| new integration tests (5 modules together) | **60/60 PASS** (54.8 s) |
| upstream tarot skill tests | **21/21 PASS** |
| existing registry / empire kernel / custom_124 tests | **12/12 PASS** |
| `python scripts/verify.py --allow-onedrive` | **VERDICT GREEN** — doctor PASS; registry 38,919 tools, 21.6 s, 0 unavailable; tool_specs 38,919 tools, 0 problems; resilience 20/20; empire 20,823 rows, 1,169 ops (1,169 invariants, 0 failing), anchor prefix ok, gate GREEN; ledger 200 recorded history rows |

## Licence verdicts (honest)

- `kata` MIT — compatible, notice kept.
- `tarot-skill` MITNC-1.0 — usable by OKTIMAS with notice/Section 2 kept;
  **not OSI-approved**; artwork is separately licensed (kept inside the skill).
- `ptan` MIT vs GPL-v3 conflict — treated conservatively as GPL/ambiguous ⇒
  **no upstream code copied**; clean-room adapter only.
- `hermes-plugins` MIT — compatible, vendor + notice.
- `fastapi-mcp-langgraph-template` MIT — compatible, vendor + notice.

## Storage / clone status

- **Local clones complete** under `external/*` (plus vendored tracked copies
  in `integrations/` / `skills/`).
- **T: storage**: staged locally at `repo_sync/standalone_2026_12_25/` (5
  tarballs + sha256 manifest; total ≈ 20.1 MB). Resumable upload script
  `scripts/store_standalone_5repos.py` targets
  `T:/OKTIMAS_REPOS_STANDALONE/`; a detached supervisor loop
  (`scripts/store_standalone_5repos_loop.py`) is retrying while the TeraBox
  FUSE mount flaps (observed: mount present but writes silently dropped /
  `WinError 995`; T: showed 990.7 GB free when up). Same environmental issue
  affects the earlier 500-batch store loops. State ledger:
  `repo_sync/state/clone_standalone_5repos.json`; logs:
  `docs/repo_queue_parts/clone_standalone_5repos_2026-12-25.log` and
  `…_supervisor.log`. Verify command when T: is healthy:
  `python -X utf8 scripts/store_standalone_5repos.py --verify`.

## Mission progress (where we stand — honest)

Measured at this record's `verify.py` run:

- **Tools:** 38,919 registered, **0 unavailable** (was 38,851 before these 5
  repos; +68 tools added now).
- **Programme:** 20,823 repository rows integrated, **1,169 distinct ops**
  with 1,169 value-level invariants, 0 failing; anchor 550 prefix intact.
- **Skills:** 462 skill folders (`skills/`), skill_hub indexes tarot + the 6
  hermes workflow skills.
- **Health:** verify GREEN, doctor PASS, resilience 20/20, startup/import
  budget PASS (registry 21.6 s), tool specs 0 problems.
- **Tests:** 60/60 new integration tests, 21/21 upstream tarot tests,
  12/12 existing registry/empire tests.
- **Not yet done / open:**
  - T: tarball copy for these 5 (mount flaky; supervisor retrying; staged
    locally with hashes).
  - Full 6,900+ test suite was **not** re-run end-to-end in this session
    (only targeted suites + verify gate) — previous machine-state baseline
    caveats remain in `docs/REPO_CAD690_INTEGRATION_TRACKER.md`.
  - ptan real package licence decision (MIT vs GPL-v3) is Hassan's call;
    current integration is clean-room only.
  - Some hermes plugins need Hermes host/env services (Langfuse, SearXNG,
    GitHub, MQTT, Qdrant, etc.) — they return their own honest errors until
    configured.
  - Next repos/lists: ready for Hassan's next batch.

*— 2026-12-26. ALLAH hamare saath hai.*
