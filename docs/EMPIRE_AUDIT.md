# EMPIRE AUDIT — 2026-12-19 (partial, measured)

Scripts: `scripts/empire_audit.py`, `scripts/cleanup_dead_weight.py`,
`scripts/final_coverage_check.py`.

## 1. Syntax — clean

| metric | value |
|---|---|
| `brain/` python modules | **16,716** |
| syntax errors | **0** ✅ |
| import failures (real) | 0 (57 entries in `import_failures.json` are intentional test probes like `brain.__lazy_missing__`) |

## 1b. Verify gate — GREEN (2026-12-19)

```
[PASS] doctor             all critical checks pass
[PASS] registry           26992 tools, 38.4s, 0 unavailable
[PASS] tool_specs         26992 tools, 0 spec problem(s)
[PASS] resilience_tests   20/20 passed
[PASS] empire             9725 rows, 1167 ops (1167 invariants, 0 failing), anchor prefix ok, gate GREEN
[PASS] ledger             200 recorded failures (append-only history)
VERDICT: GREEN
```
(Pehla run RED tha: 13 empire modules missing — concurrent agents ke specs update
ke dauran transient; dobara chalane par 0 missing.)

## 2. Tools — bohat zyada, depth kam

| metric | value |
|---|---|
| registered tools | **26,241** |
| no-arg smoke test (sample 264, every 100th) | **259 ok = 98.1%** ✅ |
| fail (needs required args, not broken) | 5 |
| tools with real execution path | measure karna baqi (Phase B) |
| stub/basic modules | **1,054** ⚠️ |

Smoke test detail: [TOOL_HEALTH.md](TOOL_HEALTH.md) ·
`brain/data/tool_health.json`

5 "failures" required arguments (`payload`, `pairs`, `query`, `base+endpoint`)
— ye bug nahi, documented input chahiye. Registry health achi hai.

**Verdict:** 26k tools ka matlab "26k capabilities" nahi. Bohat se tools
plan/spec dete hain. Mission ke liye agla kaam: **top-200 tools ko real
inputs se verify** karna aur baqi ko honest "plan-only" label dena.

## 3. Dead weight (dry-run + apply)

| item | count |
|---|---|
| zero-byte files | **345** (341 quarantined, 4 protected/thir-party) |
| duplicate file groups (sha256) | 2,128 |
| duplicate extras (same content) | 2,349 |
| empty dirs | **13 removed** |

**Applied:** zero-byte files + empty dirs → `_quarantine/dead_weight_2026-12-18/`
(delete nahi, quarantine — koi data loss nahi).
**Duplicates** abhi nahi hataye: unmein `external/OpenMontage`,
`anthropics_skills_clone`, `skills_world` jaise third-party trees bhi hain —
unko chhedna khatarnak hai. Sirf internal duplicates ke liye
`--apply-duplicates` (external/skills trees skip) available hai.

## 4. Repo coverage — complete

| metric | value |
|---|---|
| union repos | 6,826 |
| missing | **0** |
| full clones (disk-verified) | 1,438 |
| metadata-verified | 4,959 |
| dead URLs (404/moved) | 429 |

## 5. Storage (measured 2026-12-19)

| volume | free |
|---|---|
| C: | 0.8 GB (full — sirf scripts ke liye) |
| D: | 10.8 GB |
| USB F: | 0 |
| Cloud drives (G..Z, 15GB each) | ~150 GB total |

**Cloud reality check (measured):**
- `git clone` to cloud FUSE: fail/hang (`objects/info: Invalid argument`).
- `curl` tarball to cloud: 4.6s mein 0 bytes (write fail).
→ **Cloud drives par bulk clone/archive practically mumkin nahi.** Jo 1,438
clones hain woh local disks par hain; baqi repos ke verified metadata cards
mojood hain.

## 6. Next actions (roadmap Phase A → B)

1. `python scripts/run_tests.py` — full suite 0 failures ka evidence.
2. `python scripts/verify.py --allow-onedrive` — GREEN gate.
3. Top-200 tools ka real-input audit (`scripts/audit_b14_ops.py` pattern).
4. 1,054 stubs: unused = quarantine, used = fix/merge (import-graph ke saath).
5. Startup budget < 2s measure karna.
