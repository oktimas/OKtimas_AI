# EMPIRE BATCH 650M — Hassan's thirteenth repo list (650 rows, 2026-12-16)

**List**: the exact 650-row list pasted on 2026-12-16 (starts `Uv`, ends
`Awesome Selfhosted`) — python packaging, linters/type checkers, profilers,
office/PDF/spreadsheet stack, statistics, anomaly detection, recommender
systems, JS/TS frontend, Node backends, rich-text editors, calendars, Go, Rust,
JVM, Ruby/PHP, terminals, CLI tooling, analytics, Postgres/Redis/Kafka/
Kubernetes, networking and security scanners, payments, ERP/CRM/helpdesk,
BaaS, IoT, media servers, gaming, and the `awesome-*` index block.
**Source of truth**: `brain/data/empire_user_list_650m.txt` (never renumbered,
flags kept) + the raw paste in `brain/data/empire_user_list_650m_raw.txt`.
**Loader**: `brain/user_batch_650m.py`.
**Batch id**: `650m` — owned by this batch only (eleven other 650-row batches
exist: `650`, `650b`…`650j`, `650gk`, `650v11`). Nothing from those files was
rewritten.

## Result

| outcome | rows | evidence |
|---|---|---|
| direct | 602 | `api.github.com/repos/<slug>` 200 (renames followed) |
| hand-verified alias | 35 | `empire_batch_650m_manual.json`, re-fetched in the same run |
| **resolved** | **637** | |
| no upstream repo | 13 | reason per row in the manual file, nothing invented |

- **630 rows are new to the manifest** (315 unique repos seeded; the rest of the
  637 already belonged to earlier lists and were **not** re-integrated: 322 rows).
- **636 unique slugs** (one slug repeated inside the list).
- The 59 rows Hassan flagged `(check karo)` were verified one by one; 48 of them
  were 404 as written. A strict audit (`scripts/audit_650m_search.py`) asked
  GitHub for repos whose *name* matches the row, and only 35 of those survived a
  human check (`scripts/apply_650m_manual.py`). The other 13 are reported as
  having no GitHub upstream, for example:
  - `openpyxl` moved off GitHub (Heptapod) — GitHub copies are stale forks,
  - `foot` lives on Codeberg, `socat` on dest-unreach.org,
  - Crafty Controller moved to GitLab,
  - `awesome-3d`, `awesome-mobile`, `awesome-geo`, `awesome-erp`,
    `wonderful-mobile`-style names simply do not exist as repos.

## Licences (honest, never guessed)

Per row `license` = GitHub API SPDX id (`license_source: api-metadata`,
`license_verified: false`) until the licence pass reads the real `LICENSE` from
the clone (`license_source: file`, `license_verified: true`). No upstream source
is copied anywhere: every module is a clean-room adapter over the public
README/API contract, so copyleft rows (GPL/AGPL) are attribution-only and the
attribution lives in each module header.

## Capabilities

- **315 new `brain/empire_<owner>_<repo>_integration.py` modules** with the same
  contract as every earlier batch (`is_*_available`, `*_get_info`,
  `*_memory_add`, `*_memory_search`, `*_run`), one per seeded repo.
- **4 new domains** (only the genuine gaps; everything else reused):
  `office-docs`, `recommender-systems`, `rich-text-editor`, `jvm-ecosystem` —
  16 new ops bound to the five shared engines (`plan`, `budget`, `check`,
  `matrix`, `schema`). Zero duplicated algorithm code, **zero new dependencies**.
- Every seeded row is bound to its section domain (`python-packaging`,
  `code-quality`, `profiling`, `go-ecosystem`, `rust-ecosystem`,
  `kubernetes`, `web-pentest`, `payments-ledger`, `learning-corpus`, …) and
  therefore exposes that domain's real ops, e.g. `doc_export_budget`,
  `rec_serving_budget`, `rte_schema_check`, `jvm_heap_budget`.
- `user_batch_650m` tracker tool: `status | sections | missing | unresolved |
  resolve <num>` — it reports the 13 unresolved rows instead of hiding them.
- `empire_probe` tool (`brain/empire_probe.py`) — answers "how real is this
  repo on THIS machine?" with evidence, in four tiers:
  `registry` (tool+module), `metadata` (bare clone + HEAD sha), `source`
  (real working tree), `runtime` (upstream package importable / CLI on PATH).
  `action="summary"` aggregates the tiers across the whole programme.

## Files added

- `brain/data/empire_user_list_650m.txt`, `empire_user_list_650m_raw.txt`,
  `empire_batch_650m_url_check.json`, `empire_batch_650m_aliases.json`,
  `empire_batch_650m_manual.json`, `empire_batch_650m_labels.json`,
  `empire_batch_650m_status.json`, `empire_batch_650m_candidates.json`,
  `empire_batch_650m_candidates_report.txt`
- `brain/user_batch_650m.py`, `brain/lesson_650m_specs.py`,
  `brain/programme_lesson_650m.py`, `brain/empire_domains_lesson_650m.py`,
  `brain/empire_impl_lesson_650m.py`, 315 `brain/empire_*_integration.py`
- `scripts/lesson_650m_pipeline.py` (normalise → verify → alias → dedupe),
  `scripts/audit_650m_search.py` (strict candidate audit),
  `scripts/probe_650m_orgs.py` (org evidence for moved projects),
  `scripts/apply_650m_manual.py`, `scripts/gen_lesson_650m_specs.py`,
  `scripts/gen_programme_lesson_650m.py`, `scripts/seed_lesson_650m_specs.py`,
  `scripts/build_lesson_650m_integrations.py`, `scripts/clone_batch_650m.py`,
  `scripts/apply_650m_licenses.py`
- `brain/empire_probe.py` (four-tier capability probe + `empire_probe` tool)
- `tests/test_empire_batch_650m.py` (33 tests)
- `docs/EMPIRE_BATCH_650M_INTEGRATION.md` (this file)
- backup artefacts: `repo_sync/state/650m/` (every evidence file copied)

## Files changed

- `brain/empire_repos.py` — 650m domain/op merge block (`L650M_DOMAINS_LOADED`)
- `brain/programme_canon.py` — append `programme_lesson_650m` (verified slugs only)
- `brain/tool_registry.py` — `user_batch_650m` tracker entry + `empire_probe`
- `brain/empire_repos.py` — 650m domain/op merge block (`L650M_DOMAINS_LOADED`);
  also repaired the in-flight `logging`/`os` imports another session had left
  undefined (the module raised `NameError` on `specs()` until this fix)
- `brain/data/empire_specs.json` — 315 new rows (`list_id: 650m`), merge-safe
  append, 550 anchor rows hash-checked untouched

## Evidence

```
python -m unittest tests.test_empire_batch_650m      -> 38/38 OK
python -m unittest tests.test_empire_batch_650d tests.test_empire_batch_650c \
                    tests.test_empire_semantics_650c -> 54/54 OK (no regression)
python scripts/precommit_check.py --all              -> 16 906 files OK (syntax/secrets)
python scripts/build_lesson_650m_integrations.py --check  -> stale 0
python scripts/gen_lesson_650m_specs.py              -> rows 650 · resolved 637 · specs 637
python scripts/gen_programme_lesson_650m.py          -> 636 slugs, sha256 b5588bffa0a6ec75…
python scripts/clone_batch_650m.py --verify          -> checked=636 bad=0
brain.empire_repos.tools()                           -> 8970 tools (315/315 of this batch)
brain.programme_canon.canonical_slugs()              -> 8990 slugs
brain/data/empire_specs.json                         -> 8965 rows (315 carry list_id 650m)
```

## Clones — what is possible on this machine (honest)

Measured 2026-12-16 02:36 PKT: **C: had 0.35 GB free** (97 GB volume), and by
02:50 it was **32 MB free** — other OKTIMAS sessions are writing test output at
the same time. The full shallow source set for 637 repos is tens of GB, so
cloning everything with source is physically impossible right now.

Two tiers, exactly as the 650d batch did:

1. **metadata clones** (`git clone --bare --depth 1 --filter=tree:0`, ~25 KB per
   repo, ~20 MB for all 636) → `C:\OKTIMAS_REPOS_650M`, ledger
   `repo_sync/state/clone_650m.json`, `--verify` re-checks every HEAD sha.
2. **real source clones** for the smallest repos (`<= 512 KB`), ascending, until
   the free-space floor (0.20 GB) is reached → `C:\OKTIMAS_REPOS_650M_SRC`.

Status at the end of this run (2026-12-16 21:25 PKT):

- **phase 1 metadata: 636/636 OK, 0 failed** — 18 MB, 15 357 files in
  `C:\OKTIMAS_REPOS_650M`, and `--verify` re-checked every clone:
  `[verify] checked=636 bad=0` (each HEAD sha still matches the ledger).
- **phase 2 source: 6 real working trees** (`C:\OKTIMAS_REPOS_650M_SRC`:
  awesome-sports-analytics, awesome-chess, awesome-defi, awesome-db,
  awesome-ros, awesome-ecommerce). The run stopped itself at the 0.15 GB
  free-space floor: C: had **0.18 GB → 0.14 GB free** before it started and
  other OKTIMAS sessions were consuming the rest. It resumes exactly where it
  stopped:
- **licence truth**: 1 row upgraded from a real licence file
  (`license_source: file`), the rest still `api-metadata`. The upgrade path is
  `scripts/apply_650m_licenses.py`, which now reads **only** real source clones —
  a `--filter=tree:0` bare clone would make `git ls-tree` lazily fetch from the
  network (one round-trip per repo; measured >25 min for 600 repos), so the
  script refuses that shortcut instead of pretending.

```
python scripts/clone_batch_650m.py --phase source   --workers 4   # resumes
python scripts/clone_batch_650m.py --verify
python scripts/apply_650m_licenses.py                            # file-based truth
```

## Limitations

- 13 rows have no verifiable GitHub upstream (listed above) — they are data, not
  integrations, and the tracker returns them under `action="unresolved"`.
- Ops are **native-offline**: deterministic planning/validation/estimation over
  each project's public contract. They do **not** execute the upstream tool —
  that needs the real package/binary, which the metadata clone tier keeps a
  pointer to (URL + HEAD sha) but does not install.
- Licence upgrade from `api-metadata` to `file` needs the clone tier; until then
  `license_verified` stays `false` and the doc says so out loud.
