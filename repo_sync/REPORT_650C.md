# Batch 650c — Hassan's eighth list (650 AI-infra repos)

Generated 2026-12-10. This file is the honest record of what happened to every
one of the 650 rows. Nothing is rounded up.

---

## 1. What the list actually was

650 numbered rows: inference servers, gateways, model SDKs, training stacks,
eval harnesses, RAG/vector/memory layers, MCP servers, workflow engines, data
platforms, BI, ERP/CRM/commerce, booking, email, bots, analytics, feature flags,
observability, health, education, civic tech, image/video/voice, automation,
testing, notification, 3D, robotics, IoT, media, photos, games, mobile, network.

526 of the 650 rows were written by hand with a **guessed slug** (the user asked
"check karo" on each). So the first job was to find out what is actually on
GitHub, not to assume.

## 2. Row-by-row outcome

| Outcome | Rows | Meaning |
|---|---|---|
| `direct` | **89** | the slug as written exists on GitHub |
| `alias` | **455** | slug 404, but the row *label* named a real project — resolved and API-verified (e.g. row 510 "OmniParser Demo" → `microsoft/OmniParser`) |
| `none` | **106** | no upstream GitHub repo could be verified — reported, never invented |

Evidence files (append-only, never hand-edited):

* `brain/data/empire_batch_650c_url_check.json` — GitHub API answer for all 650
* `brain/data/empire_batch_650c_aliases.json` — 455 verified label→repo resolutions + 13 dropped guesses
* `brain/data/empire_batch_650c_heads.json` — exact HEAD commit for all 526 repos

544 rows resolve to a real repo → **526 unique slugs** (18 rows pointed at a repo
another row already named).

## 3. Duplicate check against the existing programme (the user asked for this)

| | Count |
|---|---|
| unique repos in this list | 526 |
| **already integrated by an earlier list** | **199** |
| genuinely new | **327** |

The 199 were *reused, not re-added*: the seeder skips a slug the manifest already
owns, so there is exactly one bridge per repo. Nothing earlier was touched — the
550-anchor prefix hash was asserted identical before and after.

## 4. What was added

| Artefact | File | Size |
|---|---|---|
| list (immutable, never renumbered) | `brain/data/empire_user_list_650c.txt` | 650 rows |
| parser + resolution | `brain/user_batch_650c.py` | 47 sections |
| curated specs | `brain/lesson_650c_specs.py` | 544 |
| canonical programme | `brain/programme_lesson_650c.py` | 526 slugs, SHA-256 pinned |
| domain vocabulary | `brain/empire_domains_lesson_650c.py` | 8 domains / 32 ops |
| native engines | `brain/empire_impl_lesson_650c.py` | 32 callables |
| integration modules | `brain/empire_<slug>_integration.py` | **327 new** |
| invariants | `tests/test_empire_semantics_650c.py` | 32 checks |
| tests | `tests/test_empire_batch_650c.py` | 25 tests |

Programme totals after this batch: **manifest 5344 rows**, **canon 5344 slugs**,
**289 domains**, **1022 ops**, **657 value-level invariants running, 0 failing**.

### Eight new domains (the only vocabulary that did not already exist)

`ai-gateway`, `spreadsheet`, `erp-suite`, `email-marketing`, `feature-flags`,
`desktop-automation`, `notification`, `game-library`.

Every other domain the list needed (inference-serving, rag-graph, vector-search,
memory, mcp-server, workflow-orchestration, data-platform, bi-analytics,
baas-cms, docs-tooling, e-commerce, crm-helpdesk, scheduling, email-server,
analytics, observability, clinical-informatics, learning-science, civic-tech,
image, video, voice-stack, asr-speech, browser-automation, test-automation,
game-engine, robotics-middleware, iot-home, rtc-media, video-editing,
photo-management, mobile-framework, network-privacy, vpn-tunnel, dns-proxy,
task-queue, ui-framework, accounting) **already existed and was reused** — that
is why this batch adds 32 ops, not 200.

Five op names collided with earlier batches (`rate_limit_plan`, `ledger_plan`,
`dedup_plan`, `library_scan`, `backup_plan`). Renamed to `gateway_rate_plan`,
`erp_ledger_plan`, `notify_dedup_plan`, `game_scan`, `save_backup_plan` so the
`setdefault` merge can never bind a repo to another repo's implementation.

## 5. Licence truth (never guessed)

| Source | Rows | `license_verified` |
|---|---|---|
| real `LICENSE`/`COPYING` file in a clone | 25 | ✅ true |
| `git show HEAD:LICENSE` inside a clone | 10 | ✅ true |
| GitHub API `license.spdx_id` | 233 | ❌ false (flagged `api-metadata`) |
| nothing found | 59 | ❌ false (`unverified`) |

Ledger rows appended to `repo_sync/LICENSE_LEDGER.md`. No upstream source was
copied into OKTIMAS — every module is a house implementation over the public
API/paper contract, with attribution in its header.

## 6. Cloning — running on `F:` (the user's decision)

Storage on this machine, measured:

| Volume | Size | Free | Write test |
|---|---|---|---|
| `C:` | 98 GB | **1.3 GB** | 8 MB in 9 ms |
| `D:` | 141 GB | **345 MB** | full |
| `F:` (USB) | 30 GB | **22.7 GB** | 3-byte file: **> 3 min**; `mkdir`: 7–29 s; `rm -rf`: > 2 min |

`F:` is the only volume with room, so the user chose it explicitly and the run
was started there. It is not fast — it is a dying stick with ~30 s latency per
directory operation — so the cloner degrades instead of giving up. Each repo
walks a three-step chain and stops at the first step that succeeds:

| Step | Command | Writes | Result |
|---|---|---|---|
| `shallow` | `--depth 1 --single-branch --no-tags` | full working tree | real source, ready to read |
| `metadata` | `+ --filter=blob:none --sparse` | commit + trees, no blobs | source on demand: `git -C <dir> sparse-checkout set .` |
| `commit` | `+ --filter=tree:0 --no-checkout` | commit object only (~100 KB) | pinned HEAD / `git log`, no tree |

So no repo is reported as a hard failure just because the USB timed out mid-tree;
the worst case is a commit-only stub that can be upgraded later with one command.
`shallow` is attempted first for repos ≤100 MB, `metadata` first above that.

```powershell
python scripts/clone_status_650c.py            # live progress
python scripts/clone_status_650c.py --failures # per-repo failure reasons
python scripts/clone_batch_650c.py --workers 3 # resume / start
```

The run is **resumable**: state is written to `repo_sync/state/clone_650c.json`
after every 5 repos, a repo already present in any known root is skipped as
`already-cloned`, and the script halts if free space on `F:` drops below 2 GB.

Pinned metadata is complete regardless of clone progress — every one of the 526
repos has remote URL, canonical slug, licence, size, default branch and **exact
HEAD commit** recorded from `git ls-remote` (no bytes written). The clone adds
local *source*, not local *identity*.

## 7. Tests

| Suite | Result |
|---|---|
| `tests.test_empire_batch_650c` (new, 25 tests) | **25/25 pass** |
| `tests.test_empire_semantics_650c` (new, 32 invariants) | **pass** |
| regression: 550 / invariants / ops / 650 / 650b / 760 / 905 / 948 / 920 / semantics | **216 ran, 4 failed** |

The 4 failures are the same 4 that were already failing before this batch
(`_suite_failures.json`, 15:24 today): programme-coverage count, ops-without-
invariant debt from other batches, semantic-coverage floor, table-count floor.
**No new regressions.** The 32 ops this batch adds are 100 % invariant-covered,
so the debt ratio improved rather than grew.

Note: run the suite with the vendored libs on the path, otherwise 4 registry
tests error on `ModuleNotFoundError: requests`:

```bash
PYTHONPATH=_pylibs python -m unittest tests.test_empire_batch_650c
```

## 8. Limitations

1. **447 repos not cloned** — disk, see §6. Metadata is pinned; source is not local.
2. **106 rows have no upstream** — mostly invented placeholder names
   (`microsoft/demo`, `apple/demo`, `*/demo`). They stay numbered and visible in
   `tool_user_batch_650c("unresolved")`.
3. **233 licences are API metadata, not file truth** — will upgrade to verified
   automatically once the clone exists.
4. **Ops are native-offline planning/validation engines**, not wrappers around
   the upstream programs. That is the project's established tier; nothing here
   pretends to execute upstream code.
5. **Concurrent sessions**: the manifest grew from 5021 to 5344 rows while this
   batch ran (another session appending). Every write here is merge-safe and
   anchor-hash-checked, but two sessions seeding at once can still race.

## 9. Mission progress

| Layer | State |
|---|---|
| requested repos in the programme | **5344** |
| native integration modules | **5344** (0 missing) |
| domains / ops | 289 / 1022 |
| value-level invariants | 657 running, 0 failing |
| repos with pinned HEAD commit | 526/526 for this batch |
| repos with local source | 79/526 for this batch (1915 overall from earlier batches) |

The gap that matters is no longer *integration* — it is **local source coverage**
and **disk**. Until the storage problem is solved, the programme is
metadata-complete and code-incomplete for the heavy repos.
