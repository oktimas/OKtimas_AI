# OKTIMAS — Empire adapter factory (2026-12-19/20)

## Problem measured

`brain/` contained **9,848** generated `empire_*_integration.py` files
(28.5 MB total).  Every one of them was the same template with a different
`SPEC` dict: ~99 lines of boilerplate per repo, ~12 lines of actual data.

`scripts/audit_adapter_templates.py` classified all 9,848 files with AST:
**9,848 template, 0 hand-written**.

## What was built

| Piece | File | Behaviour |
|---|---|---|
| Central factory | `brain/empire_factory.py` | `build_spec_map()` maps ident → manifest spec using `empire_repos.slug_of`; `build_module()` produces the exact contract (`SPEC`, `SLUG`, `SLUG_ID`, `INFO`, `is_<id>_available`, `<id>_get_info`, `<id>_memory_add`, `<id>_memory_search`, `<id>_run`) |
| Import hook | `brain/empire_factory.py`, installed from `brain/__init__.py` | `EmpireAdapterFinder` at the **FRONT of `sys.meta_path`**; it shadows template files and synthesizes missing ones from the manifest. A **custom** (non-template) adapter file is never shadowed — the finder returns None and PathFinder loads it. Orphan template files (ident not in manifest) also fall through |
| Template / custom detection | `adapter_file_kind(ident)` + `custom_ident_set()` | `missing` / `template` / `custom`; the audit writes custom idents to `brain/data/_custom_empire_adapters.json`; the hot import path checks that whitelist (no file read per adapter) so only declared custom adapters are allowed to bypass the factory |
| Compatibility helpers | `brain/empire_factory.py` | `adapter_available(ident, brain_dir)` / `module_exists()` for scripts that used `os.path.exists(...)` |
| Migration tool | `scripts/migrate_empire_adapters.py` | moves template adapters out of `brain/` into `_archive/empire_adapters_2026-12-19/` via fast same-volume `os.replace`; writes `docs/ADAPTER_FACTORY_MIGRATION.json`; `--restore` puts them back; dry-run; takes a session claim |
| Audit tool | `scripts/audit_adapter_templates.py` | parallel AST classification → `docs/ADAPTER_TEMPLATES.json` |
| Tests | `tests/test_empire_factory.py` | 8 tests: install idempotence + finder at front, unknown ident not fabricated, template file shadowed by factory, missing-file kind, synthesized contract, run/memory delegation, manifest mapping identity |
| Updated checks | `scripts/check_programme_consistency.py`, `scripts/verify_all_repos.py`, `scripts/status_lesson_650v11.py` | count factory-mapped idents as existing modules |

## Migration result (measured 2026-12-19)

* Templates scanned: **9,848**
* Moved to archive: **9,725** (mapped to manifest specs), 0 failed
* Orphan template files kept in `brain/`: **123** (no manifest spec)
* Archive: `_archive/empire_adapters_2026-12-19/`
* Manifest: `docs/ADAPTER_FACTORY_MIGRATION.json`

## Concurrency incident and the durable fix (2026-12-20)

Minutes after the move, another live session ran a generator that recreated
**9,733** template files in `brain/` (mtime 19:06:48 on 2026-12-19; verified by
mtime distribution).  Moving files alone is therefore not durable in this
shared workspace.  The finder was moved to the **front** of `sys.meta_path`
with template/custom detection:

* template file (regenerated boilerplate) → factory module is used;
* custom file (extra functions / real logic) → real file is loaded, never shadowed;
* orphan template file (no manifest spec) → real file is loaded;
* no file → factory module is synthesized;
* unknown ident → normal `ModuleNotFoundError`.

Result: active imports use **one code path** even while regenerated template
files sit on disk; the archived originals remain for restore/audit.

## Why it is safe

* Hand-written / custom adapters and orphans are never shadowed or touched.
* Files were **moved**, not deleted; `--restore` puts them back.
* Behaviour is identical by construction: the factory calls the same
  `empire_repos.run_op` and `repo_bridge.memory_add/memory_search` the
  generated files called; parity on sampled modules showed no differences in
  `slug/name/license/domain/ops/memory_namespace` (two older files gained
  `user_num`/`list_id` in `INFO`, additive only).

## Verified

* `python scripts/run_tests.py tests.test_empire_factory` →
  **9 tests, 0 failures, 0 errors** (2026-12-20, after shadowing + whitelist
  optimization).
* Parity script (2026-12-19): 20 sampled templates via factory → `bad = 0`;
  5 compared against real files → no functional field differences.
* Regression run (`test_empire_factory`, `test_empire_batch_650v11`,
  `test_agent_skills_core`, `test_core_resilience`, `test_platform_hardening`)
  → **86 tests, 0 failures, 0 errors, 0 skipped** (2026-12-20).
  One earlier attempt showed 12 transient `TypeError`s because another live
  session was editing `brain/empire_repos.py` (`_ops_of_key`) mid-run; the
  re-run after their fix was clean.
* Health gate (`python scripts/verify.py --allow-onedrive`, 2026-12-20) →
  **GREEN**: doctor pass, registry **28,232 tools / 0 unavailable** (39.6 s),
  tool_specs 0 problems, resilience **20/20**, empire **10,829 rows / 1,169
  invariants / 0 failing**, ledger 39 recorded failures.
  This ran with the factory finder at the front of `sys.meta_path` and the
  custom-ident whitelist active.

### Performance note (2026-12-20)

The first shadowing version read every template file to classify it; scanning
9.7k files on OneDrive made the full health gate slow.  The finder now uses a
cached whitelist (`brain/data/_custom_empire_adapters.json`,
`custom_ident_set()`): only idents declared custom are allowed to fall through
to PathFinder; every other manifest ident is synthesized from the manifest
without touching the file.  `scripts/audit_adapter_templates.py` regenerates the
whitelist whenever it scans.

## Limitations

1. Regenerated template files consume disk until a future cleanup pass moves
   them again; they no longer affect runtime imports.
2. The 123 orphan template files stay on disk (no manifest row to synthesize from).
3. Scripts still checking `os.path.exists("brain/empire_..._integration.py")`
   will see regenerated files as present and moved ones as absent unless they
   use `empire_factory.adapter_available` (main consistency/verify scripts updated).
4. Synthesized modules have `__file__ = "<empire_factory:...>"`; code inspecting
   module source files would see no file (intended).
5. A new manifest row gets a working adapter automatically; the manifest remains
   the review gate.
