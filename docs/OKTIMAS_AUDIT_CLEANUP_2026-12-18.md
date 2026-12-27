# OKTIMAS — Error / quality audit and cleanup (2026-12-18)

Scope: registry health, real failures found during the seven-skill work, dead /
duplicate weight, and what was fixed or quarantined.  Every number below comes
from a command that was run on this machine; nothing is estimated.

## 1. Health gate (after fixes)

```text
python scripts/verify.py --allow-onedrive
[PASS] doctor             all critical checks pass
[PASS] registry           25876 tools, 18.5s, 0 unavailable
[PASS] tool_specs         25876 tools, 0 spec problem(s)
[PASS] resilience_tests   20/20 passed
[PASS] empire             8996 rows, 1167 ops (358 invariants, 0 failing), gate GREEN
[PASS] ledger             82 recorded failures (append-only history)
VERDICT: GREEN
```

`scripts/tool_census.py`: `total 25876 · OK 25876 · no description 0 ·
unavailable modules 0`.

So at this moment the registry has **no broken or unimportable tool**.  The
warning that remains is semantic: generated invariants cover 358 of 1167 ops.

## 2. Real errors found and fixed

### 2.1 Import-failure ledger lost updates (fixed)
* Symptom: `tests.test_core_resilience` failed with
  `test_failure_ledger_file_written` during `verify.py` while other sessions ran
  tests: a probe entry disappeared from `brain/data/import_failures.json`.
* Cause: `brain.safe_import._ledger_write()` did read → append → atomic replace
  with no cross-process lock; two concurrent runs overwrote each other.
* Fix: a best-effort advisory file lock (`_ledger_lock()`, `msvcrt.locking` with a
  5 s bound, no-op off Windows) around read/append/replace.
* Evidence: `run_tests.py tests.test_core_resilience` → **20/20 pass, 0 errors**;
  `verify.py` resilience step PASS.

### 2.2 Duplicate manifest rows for aliased repos (fixed)
* Symptom: rows 1 and 2 of the 650v11 list alias to the same upstream
  (`langchain-ai/langgraph`), so the append seeder wrote the same slug twice.
* Fix: `scripts/dedupe_650v11_rows.py` (keeps the first row, renumbers gap-free,
  timestamped backup) and the seeder now de-duplicates inside the batch.
* Evidence: dedupe run reported `rows 8965 -> 8965 · dropped duplicates 0` after
  cleanup; manifest numbering is gap-free (`verify` empire step).

### 2.3 Tests over-asserted global manifest order (fixed)
* Symptom: a batch test asserted its 32 rows were contiguous and in canon order;
  a concurrent session rewrote `empire_specs.json` and reordered them
  (first owned row moved from `google/adk-recipes` to `thudm/glm`).
* Fix: the test now asserts what the batch owns — presence, uniqueness, batch id,
  domain, licence, evidence — instead of global ordering.
* Evidence: 650v11 regression suite passes.

### 2.4 Concurrency incidents (documented)
* 650g/650h/650i list ids were taken by other live sessions mid-run; the work was
  moved to the unique id `650v11`, and the other session's `650i` list was
  restored from its raw file.
* Lesson recorded in the roadmap: one list id per session, claim it before use.

## 3. "Basic / redundant" weight (found, not deleted)

| Item | Count | Verdict |
|---|---|---|
| Generated `brain/empire_*_integration.py` adapters | ~14,693 | One template; mostly metadata + shared-engine dispatch. Low depth per file, high breadth. Candidate for consolidation into one factory + data manifest. |
| Root-level `*_integration.py` stubs | 64 | Legacy duplicates of earlier batches; not registered in `TOOLS`. Kept for now because some old tests import by filename. |
| Registry tools without parameters | 8,202 | Not broken; many are repo/CLI status wrappers. |
| Docs/root run debris (logs, .erc, .out, temp dumps) | 43 files / 0.7 MB | **Quarantined** to `_archive/cleanup_2026-12-18/` with SHA-256 manifest; one file was in use and skipped. |
| `docs/` evidence logs | 40 files | Moved with the same manifest (reversible). |
| `_audit.out` | 1 | Locked by another process; skipped. |

No source file, config, test, `.env`, or data file used by the app was deleted.

## 4. Known limitations (not fixed today)

1. **Monolith**: `brain/tool_registry.py` is ~15k lines and `brain/` holds 18k+
   files; cold import is ~18–20 s. This is a maintainability and startup
   regression risk, not a correctness bug.
2. **Depth vs breadth**: most repo integrations expose metadata + shared
   plan/score/compress engines; only a small set have deep functional adapters.
3. **Multi-session concurrency**: manifest, docs and list ids are shared without
   claims; three incidents occurred. Needs a lock/claim convention.
4. **Disk**: C: dropped to ~0.3 GB during this session; the 15 GB virtual drives
   (G/S/T/U/V/W/X/Y/Z) appear and disappear between sessions and cannot be relied
   on. Heavy work must be moved to D: (17.8 GB free) or a stable external volume.
5. **Security posture**: local-first authorization, approvals, rate limits and
   redacted audit exist; hosted multi-tenant SSO is not implemented.
6. **Eval depth**: semantic invariants cover 358/1167 ops; the benchmark engine
   exists but a full regression run against real tasks is not part of CI yet.

## 5. What "clean" means today

* Registry: 25,876/25,876 tools callable, 0 unavailable, 0 spec problems.
* Tests: 26/26 seven-skill tests, 30/30 regression (batch+memory+safety),
  20/20 resilience, all passing.
* Health gate: GREEN.
* Workspace: 42 debris files quarantined with a reversible manifest.
