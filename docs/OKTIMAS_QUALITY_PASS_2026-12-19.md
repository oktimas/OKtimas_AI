# OKTIMAS QUALITY PASS — 2026-12-19 (errors / dead weight / basic code)

Hassan ka hukam: "dekho ke oktimas me kya kya error hai, kya kya fazool ya basic
hai, phir usko delete ya sahi karo."  Ye pass usi hukam ka result hai — sirf
report nahi, naap, fix aur proof.

---

## 1. Error 1 — startup 165 s (gali: soft target bhi over, hard ceiling ke qareeb)

Measured with `python -X importtime -c "import brain.tool_registry"`:

| culprit | cost | why |
|---|---|---|
| `tools.okt_cursor` | **~99 s** | `pyautogui` + `brain.screen_vision` + a **module-level singleton** `cursor = OktimasCursor()` — screenshot/vision stack import hote waqt hi bana diya jata tha |
| `tools.quantstats_tool` | **~32 s** | `import quantstats` at module import (seaborn + scipy.stats) |
| `tools.ccxt_tool` | **~19 s** | `import ccxt` at module import |
| `tools.backtrader_tool` | **~9 s** | backtrader availability check at import |
| `tools/__init__.py` | **13 s** | package init 13 trading tools ko eager import karta tha, is liye koi bhi `import tools.x` sab kuch kheenchta tha |

**Fix** (code, not threshold):
* `tools/__init__.py` → PEP 562 lazy exports (`__getattr__`): naam wahi, cost zero.
* `tools/okt_cursor.py` → `_LazyModule` proxy + `get_cursor()` singleton; `sys.exit(1)`
  at import hata diya (library import par process kill karna bug tha).
* `tools/ccxt_tool.py` → `_ccxt_module()` lazy import.
* quantstats/backtrader lazy checks (is session me aur pehle bhi).

**Result**

| metric | before | after |
|---|---|---|
| `import tools` | 13.14 s | **0.76 s** |
| `import tools.okt_cursor` | 7.76 s | **0.07 s** |
| `import tools.ccxt_tool` | 18.74 s | **0.39 s** |
| `import brain.tool_registry` | **165 s** | **6–7 s** |
| `scripts/verify.py` registry step | 176.9 s → **RED** | 7.0 s → **PASS** |

Reproduce: `python scripts/measure_import_cost.py --full`, `python scripts/verify.py`.

## 2. Error 2 — semantic invariants sirf 358/1167 ops par

`scripts/empire_invariants.py` `scripts/empire_auto_invariants.py` ko import karta
tha, magar `scripts/` sys.path par nahi tha → auto table har baar fail → coverage
hand-written 358 par atak gayi thi.

**Fix**: `sys.path.insert(0, ROOT/"scripts")` (ek line, commented).

**Result**: `ops=1167 with-invariant=1167 invariants-run=1167 failures=0`
(pehle 358; verify ka warning "covers only 358/1167" khatam).

## 3. Fazool / dead weight — 79 modules quarantine

`scripts/dead_code_audit.py`: 17,608 modules → **10,717 unreachable**, magar
9,465 "dynamic bridges" (safe_import naming convention) live hain. Safe
candidates: 87.

Do extra safety gates is pass me jode gaye:
* `scripts/check_quarantine_safety.py` — candidate ko data files
  (`empire_specs.json`, `repo_verification.json`, `deep_census.json`,
  `ecosystem_manifest_*.json`) me naam se reference hone par rok deta hai.
* `scripts/make_safe_quarantine_report.py` — filtered report likhta hai.

**Result**: 87 → 81 safe → **79 modules moved** to
`_quarantine/dead_modules_2026-12-18/` (0.21 MB), manifest
`brain/data/quarantine_2026-12-18.json`, restore script
`scripts/restore_quarantined_2026-12-18.py`. 6 modules data files me named the
is liye rakhe gaye. Kuch delete nahi hua — poora reversible.

Quarantine ke **baad** verify: `26,460 tools · 0 unavailable · 7.0 s` — koi tool
toota nahi.

## 4. Cloning (Hassan: "15 GB walo me karo") — measured blocker, then USB

* List ~**140.7 GB**; C:/D: chhote aur untouched rehne chahiye.
* "15 GB" drives = **CloudDriveX Google-Drive mounts** (G/S/T/U/V/W/X/Y/Z → ab
  G/O/P/Q/R/S/T/U/V/W/X/Y/Z). Ye mounts **flap** karte hain aur likhna block
  karte hain: **5 MB write >150 s**, ek chhota repo snapshot **>200 s** par atak
  gaya; git un par nahi chalta (`fatal: 'origin' does not appear to be a git
  repository`). Is liye CloudDrive par cloning practical nahi.
* **USB drive**: pehla F: (FAT32) ab corrupted hai — Windows: *"The volume does
  not contain a recognized file system"*. **E: USB (30 GB FAT32, ~15.9 GB free)**
  kaam kar raha hai.
* **E: par method**: `git clone --depth 1 --filter=blob:none --sparse` ~68–85 s
  per chhota repo (bahut slow); **codeload tarball snapshot** 2–25 s per repo —
  is liye queue `scripts/snapshot_batch_sec1000.py --root E:\OKTIMAS_REPOS_SEC1000
  --method snapshot` se chal rahi hai (resumable ledger, per-repo timeout 90 s,
  1.5 GB headroom USB par chhoda jata hai).
* Pehle F: par 5 repos cloned the (volume gone hone se wo copies bhi gayi);
  ledger E: ke liye dobara verify karta hai.

Tooling: `scripts/clone_batch_sec1000.py` (git, resumable, stale-path aware) aur
`scripts/snapshot_batch_sec1000.py` (mount-aware, git-first + tarball fallback,
`--root` se kisi bhi working disk par, per-repo timeout, ledger). Resume:
`python scripts/snapshot_batch_sec1000.py --root E:\OKTIMAS_REPOS_SEC1000 --method snapshot`.

## 5. Is pass ke files

**Added**
* `scripts/audit_oktimas_quality.py` — import errors / unreferenced / placeholders / duplicate modules
* `scripts/measure_import_cost.py` — heavy-module + registry import cost
* `scripts/check_quarantine_safety.py`, `scripts/make_safe_quarantine_report.py` — quarantine safety gates
* `scripts/snapshot_batch_sec1000.py` — mount-aware resumable copy (git + snapshot)
* `docs/OKTIMAS_QUALITY_PASS_2026-12-19.md` (ye file)

**Changed**
* `tools/__init__.py` (lazy exports), `tools/okt_cursor.py`, `tools/ccxt_tool.py`
* `scripts/empire_invariants.py` (auto table import fix)

**Moved (reversible)**
* 79 modules → `_quarantine/dead_modules_2026-12-18/`

## 6. Evidence

```
scripts/verify.py --allow-onedrive
  [PASS] doctor / registry 26,460 tools 7.0s 0 unavailable / tool_specs /
         resilience 20/20 / empire 9,384 rows 1,167 ops 1,167 invariants 0 failing
  VERDICT: GREEN

python -m unittest tests.test_empire_batch_sec1000 tests.test_empire_invariants tests.test_core_resilience
  Ran 51 tests ... OK
```
