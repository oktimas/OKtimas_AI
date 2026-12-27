# Kata integration — kenn-io/kata

**Date:** 2026-12-25
**Upstream:** https://github.com/kenn-io/kata
**License:** MIT (Copyright (c) 2026 Wes McKinney) — full notice at
`external/kata/LICENSE`; upstream `LICENSE` kept in `external/kata/src/LICENSE`.
**Version integrated:** v0.28.0 (Windows amd64 binary from the official
`kenn-kata` PyPI wheel, sha256
`cdd66879db99efab6f8081502d400d5c251f0be570b65b21add152ee104b938e`).

## What Kata is

Local-first issue tracking for AI-assisted software work: an agent-friendly CLI
(`kata create/list/show/claim/comment/close/search`) plus a human TUI/browser
UI and an MCP server. State lives in a local SQLite ledger (`~/.kata` by
default) — no hosted tracker needed.

## What was integrated

| Piece | Where |
|---|---|
| Binary (real upstream v0.28.0) | `external/kata/kata.exe` (102 MB, gitignored like all `external/`) |
| Full upstream source clone (read-only reference) | `external/kata/src/` (38 MB) |
| License notices | `external/kata/LICENSE`, `external/kata/src/LICENSE`, `integrations/kata/LICENSE` |
| Native adapter | `brain/kata_integration.py` |
| Registry tool | `kata` in `brain/tool_registry.py` (auto-discovered by the agent) |
| Repo binding | `.kata.toml` at OKTIMAS root → project `oktimas-tasks` |
| Ledger + daemon runtime | `data/kata_home/` + `data/kata_home/run/` (project-local, gitignored) |
| Tests | `tests/test_kata_integration.py` (7 tests — real CLI lifecycle) |

No upstream source code is vendored into `brain/`; the adapter drives the real
binary over its documented `--json` CLI envelope. Attribution/license is kept
as MIT requires.

## How it works

* `brain/kata_integration.py` resolves the binary
  (`OKTIMAS_KATA_BIN` → `external/kata/kata.exe` → `PATH`), pins
  `KATA_HOME=data/kata_home`, `XDG_RUNTIME_DIR=data/kata_home/run` (the kata
  daemon puts its socket there — measured 2026-12-25 that sandboxed Temp paths
  are rejected) and runs commands with `--project oktimas-tasks --json`.
* `data/kata_home/kata.db` is a real SQLite ledger; the daemon is auto-started
  by kata on first use and stopped with `kata daemon stop`.
* Ops that write to the ledger are **Tier 2 approval-gated**
  (`approved=True` required), matching the OKTIMAS adapter pattern.

## Tool: `kata`

Registered in `brain/tool_registry.py` with params
`op, ref, title, body, query, message, evidence, ttl, approved`.

| op | write? | args | returns |
|---|---|---|---|
| `info` | no | — | upstream/license/binary/ops metadata |
| `version` | no | — | `kata version --json` |
| `list` | no | — | open issues in project `oktimas-tasks` |
| `show` | no | `ref` | one issue (`short_id` like `22k0` or `oktimas-tasks#22k0`) |
| `search` | no | `query` | lexical search results |
| `ready` / `next` | no | — | work queues |
| `init` | **yes** | `approved=True` | bind workspace / create project (idempotent) |
| `create` | **yes** | `approved=True, title[, body]` | new issue (`short_id`) |
| `claim` | **yes** | `approved=True, ref[, ttl]` | claim ownership (default `2h`) |
| `comment` | **yes** | `approved=True, ref, body` | append comment |
| `close` | **yes** | `approved=True, ref, message, evidence` | close with evidence (kata requires >=40-char message + typed evidence, e.g. `evidence="test:python -m unittest ..."`) |

Agent usage example:

```
kata op=create title="Fix login race" body="Safari double-submits" approved=true
kata op=claim ref=<short_id> ttl=2h approved=true
kata op=close ref=<short_id> message="Fixed and verified end to end with unit tests." evidence="test:python -m unittest tests.test_x" approved=true
```

## Verification (measured 2026-12-25)

* `python -X utf8 -m unittest tests.test_kata_integration -v` → **7/7 PASS**
  (real binary version, full create → list → show → search → claim → comment →
  close lifecycle, approval gates, honest validation errors, missing-binary
  degradation, registry call via `run_tool("kata", op="info")`).
* Real ledger initialized: project `oktimas-tasks`, `data/kata_home/kata.db`,
  0 issues at setup time.
* `kata version` → `{"name":"kata","version":"v0.28.0","go":"go1.27.5",...}`.

## Storage / clone

* Local clone: `external/kata/src/` (full upstream tree) + `external/kata/kata.exe`.
* T: storage: tarball `T:/OKTIMAS_REPOS_STANDALONE/` when the TeraBox mount is
  available (T: was unmounted on 2026-12-25; the resumable store script handles
  it once mounted).

## Known limitations

* Kata's `close` requires a substantive message (≥40 chars) and typed evidence;
  the adapter surfaces kata's own validation error honestly when missing.
* The kata daemon auto-starts on first call (a background process). It is
  managed only through kata's own CLI (`kata daemon stop`); the adapter sets
  project-local runtime paths so it doesn't touch `%TEMP%` or `~/.kata`.
* Binary is Windows amd64 only in this checkout (from the official wheel); the
  adapter also accepts `OKTIMAS_KATA_BIN`/`kata` on PATH for other platforms.

*— 2026-12-25. ALLAH hamare saath hai.*
