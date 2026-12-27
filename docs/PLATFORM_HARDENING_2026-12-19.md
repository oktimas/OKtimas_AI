# OKTIMAS — Stage 0 platform hardening (2026-12-19)

Goal of this stage (from `docs/EMPIRE_ROADMAP_2027.md`): make the platform stop
corrupting itself under concurrent sessions and make "is it healthy?" a single
reproducible command.

## What was built

| Piece | File | Behaviour |
|---|---|---|
| Cross-process file lock | `brain/platform_locks.py` | `file_lock(path, timeout)` — advisory exclusive lock via `msvcrt` (no-op off Windows), bounded wait, yields `acquired` instead of hanging |
| Session claims | `brain/platform_locks.py` | `claim(list_id, owner, ttl_hours)`, `release`, `claims`; a second live owner gets a conflict instead of silently sharing the id |
| Disk policy | `brain/disk_guard.py` | free-space math, `choose_work_drive()` (stable D: then C:), `ensure_space(floor)`, status marks the 15 GB virtual drives as **ephemeral** |
| One-command CI gate | `scripts/ci_gate.py` | tool health → focused tests → `verify.py`, temp redirected to a stable drive, JSON record `docs/CI_LAST.json`, exit 0 only if all pass |
| Manifest write lock | `scripts/seed_650v11_append.py` | read+write of `empire_specs.json` now happens inside `file_lock(..., 30s)` |

Registry tools added: `platform_claim`, `disk_guard` (typed schemas in
`brain/typed_tools.py`, so `validate_tool_arguments` enforces their types).

## Usage

```powershell
# claim a list id before starting a batch (prevents 650g/650h/650i collisions)
python scripts/claim_batch.py claim 650x --owner hassan --ttl 12
python scripts/claim_batch.py check 650x
python scripts/claim_batch.py status
python scripts/claim_batch.py release 650x --owner hassan

# disk policy + chosen work drive
python -c "from brain.disk_guard import status, choose_work_drive; print(choose_work_drive()); print(status()['workspace_safe'])"

# CI (fast = no full verify; full = tool health + tests + verify)
python scripts/ci_gate.py --fast
python scripts/ci_gate.py
```

Expected conflict output:

```json
{"ok": false, "conflict": true, "list_id": "650x", "owner": "session-a",
 "hint": "use another list id or wait for expiry"}
```

## Verified

* `python scripts/run_tests.py tests.test_platform_hardening` →
  **12 tests, 0 failures, 0 errors, 0 skipped** (lock exclusivity, release,
  claim conflict, same-owner reclaim, expiry, check, CLI claim/release,
  disk math, stable drive, ephemeral marking, CI plan, registry wiring).
* `python scripts/empire_invariants.py --quiet` →
  **1167/1167 ops covered, 1891 invariants run, 100% pass, 0 failures**
  (`docs/EMPIRE_INVARIANTS.json`).
* Full CI gate `python scripts/ci_gate.py` → **GREEN** (2026-12-19 02:28):
  `tool_health_ci` PASS 19.2 s · focused `run_tests` PASS 29.2 s ·
  `verify.py` PASS 49.4 s, with registry **26,350 tools / 0 unavailable**,
  tool_specs 0 problems, resilience **20/20**, empire **9,373 rows / 1,167
  invariants / 0 failing**, ledger 200.  Record: `docs/CI_LAST.json`.

One earlier CI run was RED during concurrent sessions: `verify.py` reported 147
failing empire invariants while another session was rewriting the manifest; the
invariant audit immediately afterwards reported 0 failures and 100% pass, and
the re-run above is GREEN.  The failed record was kept in git history/JSON
rather than hidden — that race is exactly what Stage 0 exists to remove.

## What is still open in Stage 0

1. Every writer of `empire_specs.json` / repo cards / docs indexes should use
   `file_lock` — only the 650v11 append seeder is patched so far; older one-off
   scripts are not.
2. `ci_gate.py` is not yet wired into the pre-commit path
   (`scripts/precommit_check.py`) — it runs too long for every commit.
3. Claims are a convention; nothing forces a session to take one. A wrapper for
   new batch scripts is the next step.
4. Disk guard reports; it does not yet auto-move large outputs. The rule remains:
   heavy work on D:, never on the ephemeral 15 GB letters.

## Why this matters for the mission

The 2027 roadmap's first requirement is a platform that never corrupts itself.
Three collisions (650g/650h/650i), one lost ledger entry and one full disk were
observed in 48 hours of real use. This change turns those from "hope" into
checked behaviour, with tests and a one-command gate.
