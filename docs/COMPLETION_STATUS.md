# Completion status — lists #920 and #650F (2026-12-16)

Ye ek hi page me sach hai: kya mukammal hua, kya baqi hai, aur kyun.

---

## 1. Mukammal (verified)

### List #920 — HPC / scientific / systems batch
| Cheez | Number |
|---|---|
| Rows | 920 (702 asli repos, 218 closed-source/duplicate) |
| Manifest (`list_id: "920"`) | **610 rows** — 702/702 repo rows accounted |
| Native modules | 610 (`brain/empire_<slug>_integration.py`) |
| Naye domains / ops | 18 / 67 (`brain/domains_920.py`, `b920_impl_*.py`) |
| Tests | **24/24 OK** (`tests/test_lesson_920.py`) |
| Upstream verification | 556 ok · 38 redirect · 17 slug repairs · 11 unconfirmed · 3 unchecked |
| Licence verified (disk) | 501 |

### List #650F — frameworks batch (Spatie/Laravel/Django/NestJS/Go/Rust/JVM/data/DB/BaaS)
| Cheez | Number |
|---|---|
| Rows | 650 |
| Manifest (`list_id: "650F"`) | **525 naye rows** (125 pehle se thay) |
| Native modules | 525 |
| Tests | **16/16 OK** (`tests/test_lesson_650f.py`) |
| Upstream verification | 406 ok · 33 redirect · 86 missing (placeholder/sub-path rows) |
| Licence verified (disk) | 411 |

### Poore workspace ke totals (2026-12-16)
```
manifest rows ....... 8965
native modules ...... 8991
registered tools .... 8970
domains ............. 331
```

Har row ka `run_op(spec, op, **kwargs)` contract hai: `{"ok": True, ..., "verdict": "..."}`
— input missing ho to named error, kabhi raise nahi.

---

## 2. Baqi — sirf ek cheez: upstream source copy

Ye **code ka kaam nahi**, data transfer hai. Machine par GitHub `git clone`
300 s timeout deta hai aur HTTPS tarball bhi bohat slow hai.

**2026-12-18 update:** 15 GB wale drives (G/T/U/V/W/X/Y/Z) **detach ho gaye**;
is waqt sirf C: (6.67 GB), D: (14.71 GB) aur F: (0 GB, bhar gaya) maujood hain —
aur Hassan ne C/D ko chhorne ko kaha hai. Is liye source copy ke liye **koi
destination hi nahi** bacha. Jab bhi koi drive/space mile, ye commands chal jayen
gi (resumable):

```
source on disk:  list #920 118/702   |  list #650F 57/650
```

Resume (jab network/drive theek ho):

```powershell
# ARCHIVE MODE (2026-12-20 se default recommendation):
# 15 GB drives par extraction WinError 1117 deta hai (hazaron chhote files).
# Archive mode har repo ko ek .tar.gz + sidecar .json me rakhta hai (licence
# tarball ke andar se parh kar sidecar me likhta hai) — reliable aur fast.
python scripts/snapshot_wave_920.py --wave repo_sync/targets/w650f_a.txt `
    --dest E:\OKTIMAS_REPOS --archive --workers 2 --cap-mb 100 --floor-gb 2 `
    --state repo_sync/state/snap_650f_a_arch.json
python scripts/snapshot_wave_920.py --wave repo_sync/targets/w650f_b.txt `
    --dest E:\OKTIMAS_REPOS --archive --workers 2 --cap-mb 100 --floor-gb 2 `
    --state repo_sync/state/snap_650f_b_arch.json
python scripts/snapshot_wave_920.py --wave repo_sync/targets/w920_a.txt `
    --dest E:\OKTIMAS_REPOS --archive --workers 2 --cap-mb 100 --floor-gb 2 `
    --state repo_sync/state/snap_920_a_arch.json
python scripts/snapshot_wave_920.py --wave repo_sync/targets/w920_b.txt `
    --dest E:\OKTIMAS_REPOS --archive --workers 2 --cap-mb 100 --floor-gb 2 `
    --state repo_sync/state/snap_920_b_arch.json

# index + licence truth from every mounted drive (archives + extracted dirs)
python scripts/index_source_archives.py --roots E Q Y Z

# purana extraction mode (jab drive healthy ho):
python scripts/snapshot_wave_920.py --wave repo_sync/targets/w650f_a.txt `
    --dest E:\OKTIMAS_REPOS --workers 2 --cap-mb 100 --floor-gb 2
```

Dono scripts resumable hain (marker files: `.oktimas_source_snapshot.json`,
`.oktimas_clone_ok`, `_archives/<name>.tar.gz` + `.json`) — dobara chalane par
sirf baqi repos aate hain.

**Drive reality (2026-12-20):** 15 GB volumes (E/Q/Y/Z/... ) bar-bar mount/unmount
hote rehte hain aur kai dusri sessions bhi unhi drives par clone/archive kar rahi
hain. Is liye archive mode chuna gaya: ek repo = ek file, extraction nahi.

**Detached workers (2026-12-20):** DSH background jobs session reset par mar jate
hain, is liye workers **Start-Process** se detached chalaye jate hain:

```powershell
pwsh -File scripts/start_source_fetch_detached.ps1 -Drive E
python scripts/source_fetch_status.py     # ek command me progress
```

`scripts/start_source_fetch_detached.ps1` 4 archive streams + sharded suite start
karta hai; `scripts/source_fetch_status.py` state files se progress batata hai.

**Ye baqi hai is liye main "sara kaam ho gaya" ka final jumla nahi bol raha.**
Integration (jo asli capability deta hai) mukammal hai; source mirroring alag,
environment-bound task hai.

---

## 3. Honest limitations

1. 86 rows (#650F) aur 11 rows (#920) ka koi verified upstream nahi — in ka
   module hai, clone nahi hoga. `link_status` me sach likha hai.
2. `forge.nemo-ocean.eu` jaisa catch-all host verification ke liye blacklisted
   hai (us ne pehle 29 false positives diye thay — revert kiye gaye).
3. Workspace me dusri sessions bhi manifest likhti hain; har seeder merge-safe
   hai (freshest re-read + anchor hash check).
4. Full 6900+ test suite ka combined run is machine par StackOverflow se girta
   hai; related suites alag chal kar green hain (920: 24/24, 650F: 16/16,
   empire_kernel 7/7, empire_ops 14/14).

---

## 4. Files

- Docs: [LIST_920_INTEGRATION.md](LIST_920_INTEGRATION.md), [LIST_650F_INTEGRATION.md](LIST_650F_INTEGRATION.md), ye page
- Pipelines: `scripts/audit_lesson_920.py`, `scripts/gen_lesson_920_specs.py`,
  `scripts/seed_lesson_920_specs.py`, `scripts/gen_lesson_650f.py`,
  `scripts/seed_lesson_650f_specs.py`, `scripts/verify_list_http.py`,
  `scripts/verify_920_http.py`, `scripts/fix_920_urls.py`,
  `scripts/clone_wave_920.py`, `scripts/snapshot_wave_920.py`,
  `scripts/apply_licenses_list.py`
- Data: `brain/data/empire_user_list_920.txt`, `brain/data/empire_user_list_650f.txt`,
  `repo_sync/state/*.json`, `repo_sync/targets/*.txt`
