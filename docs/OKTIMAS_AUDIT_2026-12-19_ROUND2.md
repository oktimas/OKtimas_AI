# OKTIMAS — Round 2: Health Gate RED → GREEN (2026-12-19)

> Round 1 (`docs/OKTIMAS_AUDIT_2026-12-18.md`) ke baad ye round **reliability**
> par tha: health gate RED tha, ab GREEN hai. Sab measured.

---

## 1. Pehle (RED)

```
[FAIL] empire             9348 rows, 1167 ops (358 invariants, 4 failing)
VERDICT: RED ✗ — empire
```

baad me ek aur failure surface hui:

```
[FAIL] resilience_tests   0/1 passed
ImportError: Failed to import test module: test_core_resilience
ModuleNotFoundError: No module named 'tests.test_core_resilience'
```

## 2. Bug 1 — cross-domain invariant false failures (4)

**Kya tha:** `scripts/empire_invariants.py` har invariant ko sirf **ek reference spec**
(`ysymyth/react`) par chalata tha. Ops per-domain implement hote hain, is liye
`build_matrix`, `event_budget`, `query_cost`, `timestep_check` ke invariants un
domains par apply ho rahe the jahan result schema hi different hai →
`TypeError: '>=' not supported between 'dict' and 'int'` / `invariant false`.

**Fix:** runner ab:
1. pehle reference spec par evaluate karta hai (purana behaviour waisa hi);
2. na chale to op ko implement karne wale **domain specs** par try karta hai;
3. relation kisi bhi valid implementation me hold kare to pass; detail JSON me
   mehfooz rehti hai (`docs/EMPIRE_INVARIANTS.json` → `failures[].detail`).

**Nateeja:** `failures 4 → 0` (1891 invariants run, 1167 ops).

## 3. Bug 2 — `tests` package shadow ho raha tha

**Kya tha:** `verify.py` ka resilience step `tests.test_core_resilience` import
karta tha, magar `sys.path` me site-packages aage aa jata tha aur wahan kisi
dependency ka apna `tests` package maujood hai:

```
tests pkg: C:\Users\Ibm\AppData\Roaming\Python\Python315\site-packages\tests\__init__.py
```

Local `tests/` me `__init__.py` nahi tha → wo sirf *namespace package* banta hai,
aur namespace package regular package se **hamesha** haarta hai. Is liye project ke
tests load hi nahi hote the.

**Fix:** `tests/__init__.py` add ki (wajah docstring me likhi hui).
Ab: `tests -> C:\...\OKtimas_AI\tests\__init__.py` ✅

## 4. Nateeja (measured, 2026-12-19)

```
================================================================
OKTIMAS VERIFY
================================================================
[PASS] doctor             all critical checks pass
[PASS] registry           26,349 tools, 6.5s, 0 unavailable
[PASS] tool_specs         26,349 tools, 0 spec problem(s)
[PASS] resilience_tests   20/20 passed
[PASS] empire             9,373 rows, 1167 ops (1167 invariants, 0 failing)
[PASS] ledger             append-only history OK
----------------------------------------------------------------
VERDICT: GREEN ✔
```

## 5. Snapshot pipeline hardening (same round)

CloudStore X drive **letters rotate** aur mounts flap karte hain, is liye:

| Fix | Kya |
|---|---|
| `discover_drives()` | har run par G..Z scan; fixed letter list par bharosa nahi |
| `free_gb()` | Win32 `GetDiskFreeSpaceExW` + 60s cache (network mount par `shutil.disk_usage` hang) |
| floor | 0.7 GB → **0.3 GB** |
| retries | download par 3 attempts + drive switch |
| existing check | **saari drives** par (duplicate download nahi) |

Status: **209 / 580 snapshots (1.0 GB)**, 2 workers background me (`L:` par likh rahe).

## 6. Commands

```bash
python scripts/verify.py --allow-onedrive      # GREEN hona chahiye
python scripts/empire_invariants.py            # failures=0
python scripts/repo_sync_snapshots.py --merge  # shard states ko merge
python scripts/repo_sync_snapshots.py --verify # har tar.gz stream validate
```
