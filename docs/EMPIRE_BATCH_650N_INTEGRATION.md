# EMPIRE BATCH 650N — Hassan's 500-URL AI-agent / skills / MCP list (2026-12-19)

**List**: 500 GitHub URLs pasted by Hassan on 2026-12-19 — AI agents, agent
skills (`SKILL.md` packages), MCP servers/hosts, agent frameworks, CLIs and
desktop apps, benchmarks, RL environments and awesome-* indexes.
**Source of truth**: `brain/data/empire_user_list_650n.txt` (exact order,
never renumbered) + the raw paste in `brain/data/empire_user_list_650n_raw.txt`.
**Loader**: `brain/user_batch_650n.py`.
**Batch id**: `650n` — owned by this batch only; no other batch file was touched.

## Result

| outcome | rows | evidence |
|---|---|---|
| direct | 499 | `api.github.com/repos/<slug>` 200 (2 of them are GitHub redirects of moved/renamed repos: #376 `ibm-opensource/AssetOpsBench` → `ibm-foundation/AssetOpsBench`, #439 `danielwh2/sprite-stacking` → `danielwh2/ply2d`) |
| alias (hand-verified) | 0 | — |
| **resolved** | **499** | |
| no upstream repo | 1 | #209 `michaelshimeles/ralphy` is 404; the label `ralphy` matches several unrelated forks/integrations, so it was **left unresolved** with that reason (`empire_batch_650n_manual.json`) |

- **36 rows already belonged to earlier batches** — never re-integrated.
- **463 new rows seeded** into `brain/data/empire_specs.json` (`list_id: 650n`),
  merge-safe append, 550 anchor rows hash-checked untouched.
- **499 unique slugs** (no duplicate inside the list).

## Domains

- 499 rows are mapped onto **100 registered domains** (100 different domains,
  from `agent-sdk` / `agent-harness` / `multi-agent` / `mcp-server` /
  `mcp-host` / `memory` / `rag-graph` / `computer-use` / `browser-automation` /
  `web-pentest` / `security-ops` / `voice-stack` / `video-editing` /
  `rl-environment` / `rl-library` / `learning-corpus` / `benchmark` …).
- **1 new domain** (the only genuine gap; everything else reused):
  **`agent-skills`** — 4 ops bound to the five shared engines:
  `skill_plan` (plan), `skill_manifest_check` (check), `skill_token_budget`
  (budget), `skill_matrix` (matrix). Zero duplicated algorithm code, **zero new
  dependencies**.
- `domain_for()` uses block defaults (blocks of 10) plus an explicit
  `DOMAIN_OVERRIDE` table for every row whose topic differs from its block.

## Capabilities

- **463 new `brain/empire_<owner>_<repo>_integration.py` modules** with the same
  contract as every earlier batch (`is_*_available`, `*_get_info`,
  `*_memory_add`, `*_memory_search`, `*_run`), one per seeded repo.
- `user_batch_650n` tracker tool: `status | sections | missing | unresolved |
  resolve <num>` — reports the 1 unresolved row instead of hiding it.
- Matches the mission rule from 650m: ops are **native-offline** (deterministic
  planning / validation / estimation over each project's public contract) and
  do not execute the upstream tool — `empire_probe` shows the four evidence
  tiers per repo (registry / metadata / source / runtime).

## Files added

- `brain/data/empire_user_list_650n_raw.txt`, `empire_user_list_650n.txt`,
  `empire_batch_650n_url_check.json`, `empire_batch_650n_aliases.json`,
  `empire_batch_650n_manual.json`, `empire_batch_650n_labels.json`,
  `empire_batch_650n_status.json`
- `brain/user_batch_650n.py`, `brain/lesson_650n_specs.py`,
  `brain/programme_lesson_650n.py`, `brain/empire_domains_lesson_650n.py`,
  `brain/empire_impl_lesson_650n.py`, 463 `brain/empire_*_integration.py`
- `scripts/lesson_650n_pipeline.py` (normalise → verify → alias → dedupe),
  `scripts/gen_lesson_650n_specs.py`, `scripts/gen_programme_lesson_650n.py`,
  `scripts/seed_lesson_650n_specs.py`,
  `scripts/build_lesson_650n_integrations.py`, `scripts/clone_batch_650n.py`
- `tests/test_empire_batch_650n.py` (35 tests)
- `docs/EMPIRE_BATCH_650N_INTEGRATION.md` (this file)
- backup artefacts: `repo_sync/state/650n/` (every evidence file copied)

## Files changed

- `brain/empire_repos.py` — 650n domain/op merge block (`L650N_DOMAINS_LOADED`)
- `brain/programme_canon.py` — append `programme_lesson_650n` (verified slugs only)
- `brain/tool_registry.py` — `user_batch_650n` tracker entry
- `brain/data/empire_specs.json` — 463 new rows (`list_id: 650n`)
- `scripts/seed_lesson_650n_specs.py` — concurrency-hardened: retries the atomic
  replace (several sessions write this manifest at once) and re-reads the file
  to prove its rows survived before reporting success.

## Evidence

```
python -m unittest tests.test_empire_batch_650n      -> 35/35 OK
python scripts/gen_lesson_650n_specs.py              -> rows 500 · resolved 499 · specs 499
python scripts/gen_programme_lesson_650n.py          -> 499 slugs, sha256 df3cf175a8890907…
python scripts/seed_lesson_650n_specs.py             -> +463 new, 36 already present,
                                                        anchor untouched: True
python scripts/build_lesson_650n_integrations.py     -> 463 modules written
```

## Clones

- **metadata**: `scripts/clone_batch_650n.py --phase metadata` — 499 bare clones
  (`--depth 1 --filter=tree:0`) in `C:\OKTIMAS_REPOS_650n`, ledger
  `repo_sync/state/clone_650n.json`, `--verify` re-checks each HEAD sha.
- **source**: `--phase source` clones the smallest repos (`--depth 1
  --single-branch`) into the system drive (cap/floor guarded) — resumable.
  The 15 GB rclone mounts are auto-discovered at run time; they change letters
  between sessions (the 650m script learned that the hard way).

## Limitations

- #209 `michaelshimeles/ralphy` is unresolved (404 upstream).
- Ops are deterministic native-offline planners, not the upstream programs.
- Licence truth starts at GitHub API SPDX metadata and is only upgraded from a
  real LICENSE file inside a source clone (never guessed).
