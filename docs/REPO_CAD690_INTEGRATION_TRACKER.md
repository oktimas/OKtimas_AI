# CAD/CNC 690-list Integration Tracker (2026-12-07)

Hassan ki 690-repo CAD/CNC/manufacturing list (`docs/repo_queue_parts/batch_cad690_list_2026-12-07.txt`)
ka queue registration + one-by-one integration record.

## Duplicate check (scripts/duplicate_check_cad690.py)

| Section | Count |
|---|---:|
| Total | 690 |
| Already cloned on D: | 83 |
| Already in master queue | 65 |
| Totally new (registered) | 542 |
| Regex miss | 0 |

## Queue registration (scripts/register_cad690_queue.py)

- Master queue: 1563 -> **2105** entries (backup:
  `docs/oktimas_repo_queue.backup_before_cad690_2026-12-07.json`).
- Sab naye entries `REGISTERED` status ke sath — **no fake DONE**, sab
  verification flags false jab tak per-repo verification na ho.
- Gap fix: `CiwPython/Ciw` D: par cloned tha (purana batch) magar queue
  entry nahi thi — ab queue_id 2115 par registered.

## Integration environment (sach, measured 2026-12-07)

- **D: drive 0.0 GB free** — koi naya clone mumkin nahi (1674 clones already).
- **C: drive 2.2 GB free** — bulk clone ke liye kam; OneDrive bhi is par hai.
- `C:\Python315\Lib\site-packages` par **Access denied** (WinError 5) is
  session se, aur `--user` install disabled — pichli batches ke
  "installed" claims is interpreter par ab import nahi hote (holidays,
  langchain, pandas, zstandard sab missing).
- Working hal: **`pip install --target _pylibs/`** (project-local, bina
  admin). Adapters `_pylibs` ko sys.path mein daal ke import karte hain.

## Integrated repos (one-by-one, live-verified)

| # | Repo | License | Package | Adapter | Tests |
|---:|---|---|---|---|---|
| 361 | dralshehri/hijri-converter | MIT | `hijridate` 2.3.0 | `brain/repo690_361_hijridate.py` | pass |
| 89 | salabim/salabim | Apache-2.0 | `salabim` 26.0.9 | `brain/repo690_89_salabim.py` | pass |
| 90 | CiwPython/Ciw | MIT | `ciw` 3.2.7 | `brain/repo690_90_ciw.py` | pass |

Test file: `tests/test_repo690_cad_batch.py` — **9/9 pass**
(`scripts/run_tests.py tests.test_repo690_cad_batch`, 2026-12-07).
Sab adapters: approval-gated (Tier 2 pattern, `repo684_588` style),
seed-deterministic, no implicit LLM/API call, package-missing par
graceful ok=False.

### Live-verified output (2026-12-07)

- hijridate: 2026-12-07 -> Hijri **1448-06-27** (Jumada al-Akhirah, Monday);
  reverse roundtrip exact.
- salabim: 100-part station simulation, mean wait 2.747, queue max 7.797
  (seed 42, reproducible).
- ciw: 2518 customers served, server utilization 0.318 (seed 42,
  reproducible).

## Blocked repos (honest verdicts)

| Repo | Blocker | Evidence |
|---|---|---|
| CadQuery (#1) | `cadquery-ocp` (OCCT kernel) ka **Python 3.15 wheel nahi hai** (cp39–cp313 max) | `pip install --dry-run cadquery-ocp` -> "No matching distribution found" (2026-12-07) |
| build123d (#3) | wahi OCP dependency | same PyPI resolution |
| CQ-editor (#2), OpenSCAD (#6), FreeCAD, PrusaSlicer, Wireshark etc. | C++/Qt apps — Python package bridge se hi integrate hote; clone D: full ki wajah se pending | D: 0GB free |

CadQuery queue entry (queue_id 1564) par license verified (Apache-2.0,
wheel metadata) + blocker note recorded. Adapter
`brain/cadquery_integration.py` mojood hai, no-op bridge.

## Agla qadam

1. ~~Hassan se zaroorat: D: par jagah~~ — **Hassan ne ijazat + hukam de diya
   (2026-12-07 "ha shuro karo"): temp safai + clone shuru.** Temp cleanup se
   607MB freed, 58,860 files deleted, 705 locked-skip (manifest
   `logs/temp_cleanup_2026-12-07.txt`; categories: Temp/opencode stale
   sessions, Temp/WinGet cache, >7d files — dsh-workspace-changes-* aur
   scoped_dir* excluded). Clone driver `scripts/batch_clone_cad690.py`
   ab **C: repos/cad690/** par chal raha hai (700MB disk-guard, resumable,
   shallow `--depth 1`, status log
   `docs/repo_queue_parts/batch_cad690_clone_status_2026-12-07.txt`).
   Pehla run D: par guard-stop hua (160MB bachi thi — concurrent session
   D: kha raha hai; D:/OKTIMAS_REPOS 1674->1767 entries us din).
2. ~~Agle pip-installable repos~~ — **ho gaye** (batch 2, neeche).
3. C++ apps (OpenSCAD/FreeCAD etc.) ka verdict exe-wrapper integration
   par lena — clone ke bagair bhi executable install + wrapper tool se
   functionality mil sakti hai (disk permitting).

## Full-suite note (2026-12-07, sach)

`scripts/run_tests.py` full run v2 (disk cleanup ke baad): **7946 tests —
78 failures, 476 errors, 11 skipped, exit 1** (v1 disk-full par 3411 errors
the — ENOSPC false-red). Yeh failures aaj ke integration changes se NAHI:
sab machine-state hain — optional deps is interpreter par installed nahi
(pip list sirf `pip`; kafka/NATS/Temporal/statsforecast ke
ModuleNotFoundError warnings), AuthError/DocError env issues. Aaj ke
changes sirf additive hain (naye brain/tests/docs/scripts files); CAD-690
batch ke apne **20/20 tests green**; precommit gate **OK** (6608 files).
Baseline 0-failures claim (AGENTS.md, 2026-12-05) ab is interpreter par
hold nahi karta — 456-pinned lock kabhi is machine par install nahi hua.


## Integrated repos — batch 2 (2026-12-07, late)

| # | Repo | License | Package | Adapter | Tests |
|---:|---|---|---|---|---|
| 362 | fitnr/convertdate | MIT | convertdate 2.5.1 | brain/repo690_362_convertdate.py | pass |
| 549 | rspeer/wordfreq | Apache-2.0 | wordfreq 3.1.1 | brain/repo690_549_wordfreq.py | pass |
| 148 | hhursev/recipe-scrapers | MIT | recipe-scrapers 15.14.0 | brain/repo690_148_recipe_scrapers.py | pass |

Test file: tests/test_repo690_cad_batch2.py — 11/11 pass (total CAD 20/20).

### Live-verified output (2026-12-07)

- convertdate: 2026-12-07 Gregorian -> Islamic 1448-06-26 (tabular calendar;
  hijridate ka Umm al-Qura 1448-06-27 deta hai — dono sahi apne algorithm par,
  roundtrip exact), julian_day bhi return hota hai.
- wordfreq: 'empire' zipf = 4.54 (en), top_n option bhi.
- recipe-scrapers: 750 supported domains listed read-only; scrape Tier 2
  approval-gated external fetch.

## Integrated repos — batch 3 (2026-12-07, main session)

| # | Repo | License | Package | Adapter | Tests |
|---:|---|---|---|---|---|
| 134 | OliverSherouse/wbdata | MIT | wbdata 1.1.0 | brain/repo690_134_wbdata.py | pass |
| 299 | scrapinghub/price-parser | BSD-3-Clause | price-parser 0.5.1 | brain/repo690_299_price_parser.py | pass |
| 547 | dwyl/english-words | Unlicense | english-words 2.0.2 | brain/repo690_547_english_words.py | pass |

Test file: tests/test_repo690_cad_batch3.py — 9/9 pass (CAD total 29/29).

### Live-verified output (2026-12-07)

- english-words: 'empire' -> is_english True (web2 list, 234,450 words);
  nonsense word False.
- price-parser: '$1,299.99' -> amount 1299.99, currency '$'; 'PKR 2,50,000/-'
  bhi parse hota hai.
- wbdata: LIVE World Bank API call verify hui ('pakistan' query -> MENA
  aggregates rows). EXTERNAL api.worldbank.org — approval-gated (Tier 2).

### Clone run 2 (C:, 2026-12-07)

`scripts/batch_clone_cad690.py` env-overridable (CAD690_TARGET/
CAD690_MIN_FREE_MB). Run-2 target: project `repos/cad690/`, guard 700MB.
Cloned (list order): cadquery, cq-editor, build123d, cq_warehouse,
vscode-ocp-cad-viewer, openscad, solvespace, + chal raha hai. C: par
0.45GB reh kar guard agle repo par rukne wala hai — resumable, temp
cleanup ke baad dobara `CAD690_MIN_FREE_MB=700` chala do.

### Ready-but-disk-pending (probed, cp315-compatible, install nahi hui)

| Repo | Package | Note |
|---|---|---|
| 91 | PyJobShop 0.0.9 | ortools+matplotlib+pandas (~500MB+) — clone driver khatam hone ke baad |
| 108 | UTide 0.4.0 | scipy+numpy |
| 115 | OpenMDAO 3.45.2 | scipy+networkx+numpy |
| 177 | CoolProp 8.1.0 | cp315 wheel MAUJOOD hai (khushkhabri!) — numpy dep |
| 178 | thermo 0.6.1 | scipy+pandas+fluids+chemicals |

Sab dry-run verified 2026-12-07. Disk free hone par pip --target _pylibs
se ek-ek install + adapter + test.

## Batch 4: _pylibs native integration (2026-12-08, COMPLETE)

5 repos pip `--target _pylibs/` se installed + functional adapters + tests
`tests/test_repo690_cad_batch4.py` **19/19 OK**. Queue register:
`scripts/register_repo690_batch4.py` (4 updated + 1 added [pyais], total 2874).

| # | Repo | Package | License | Live-verified |
|---|---|---|---|---|
| 55 | devbisme/skidl | skidl 3.0.0 | MIT | R-part template + 2 nets bana, pins OK |
| 62 | FreeOpcUa/opcua-asyncio | asyncua 2.1.0 | LGPL-3.0 (adapter-only) | Server object local, no bind |
| 91 | PyJobShop/PyJobShop | pyjobshop 0.0.9 | MIT | 2-task flowshop solve -> makespan 5.0 OPTIMAL |
| 93 | M0r13n/pyais | pyais 3.3.1 | MIT | NMEA decode: mmsi=227006760 type=1 |
| 133 | cid-harvard/py-ecomplexity | ecomplexity 0.5.3 | MIT | 8x10 matrix -> 80/80 ECI/PCI values |

### Debug notes (2026-12-08)

- pyjobshop 0.0.9 ke sath ortools 10.0.0 + **protobuf 7.36.2** chahiye
  (user-site ka purana protobuf 6.x gencode mismatch deta tha — _pylibs
  upgrade ne shadow fix kiya). `solve(display=False)` — `log=` kwarg nahi.
- skidl 3.0.0: KiCad libs installed nahi, is liye SKIDL-tool programmatic
  Part/Pin template use hota hai (bundled, no external lib needed).
- ecomplexity: **constant diversity (sab row-sums barabar) par ECI/PCI NaN**
  (corrcoef degenerate) — demo matrix varied row-sums ke sath di gayi hai.
  `cols_input` keys: time/loc/prod/val.
- Baqi disk-pending (UTide, OpenMDAO, CoolProp, thermo) abhi bhi pending.

## Batch 5: CoolProp + UTide (2026-12-08, COMPLETE)

`tests/test_repo690_cad_batch5.py` **9/9 OK**. Register:
`scripts/register_repo690_batch5.py`.

| # | Repo | Package | License | Live-verified |
|---|---|---|---|---|
| 177 | CoolProp/CoolProp | CoolProp 8.1.0 | MIT | Water boiling 373.124K (textbook!), rho@300K=996.56 |
| 108 | wesleybowman/UTide | utide 0.4.0 | MIT | Harmonic fit: M2=1.2, S2=0.5 exact, recon err < 0.05 |

### Gotchas (2026-12-08)

- **utide numeric `t` units bug:** numeric hours par amplitudes ~1e11
  (galat frequency basis); datetime objects par exact. Adapter t ko
  datetime anchors mein convert karta hai.
- utide "auto" constituent selection clean synthetic par 0 deta hai —
  explicit `constit=[...]` list use hoti hai.
- CoolProp ka cp315 wheel pehle se maujood tha — install smooth.
- OpenMDAO + thermo install background mein chal rahi hai (heavy deps).

## Batch 6: OpenMDAO + thermo (2026-12-08, COMPLETE)

`tests/test_repo690_cad_batch6.py` **7/7 OK**. Register:
`scripts/register_repo690_batch6.py`.

| # | Repo | Package | License | Live-verified |
|---|---|---|---|---|
| 115 | OpenMDAO/OpenMDAO | openmdao 3.45.2 | Apache-2.0 | Paraboloid minimize: f=-12.333 at (5.333, -4.667) — sahi optimum |
| 178 | CalebBell/thermo | thermo 0.6.1 | MIT | water rho@300K=996.56 kg/m3 — **CoolProp se EXACT match** (cross-verified) |

### CAD690 _pylibs integration ab COMPLETE: 9 repos, 35/35 tests

Batches 1-3 (pehle): hijridate, salabim, ciw, convertdate, wordfreq,
recipe-scrapers, wbdata, price-parser, english-words.
Batches 4-6 (aaj): skidl, opcua-asyncio, PyJobShop, pyais, py-ecomplexity,
CoolProp, UTide, OpenMDAO, thermo.
BLOCKED: CadQuery/build123d (cp313 max wheel, cp315 nahi).

## T: storage migration (2026-12-23 → 2026-12-24, Hassan ka rule: storage T: par)

### Kyun tar.gz (T: par git seedha nahi chalta)
- T: = TeraBox Drive (rclone SMB mount, 1TB). Wahan `git clone`/`git init`
  fail: `error: chmod on //server/TeraBox Drive/.../.git/config.lock failed
  ... fatal: could not set 'core.filemode' to 'false'` (verified 2026-12-23).
- Mount unstable hai: app crash (`spawn ENOMEM` — RAM pressure), auth expiry
  (`jsToken not found`), rate-limit (`frequency of operation is too soon`),
  har 1-2 min restart. 1GB single-file upload restart mein marta tha.
- Solution: LOCAL clone (`--depth 1 --single-branch`) -> tar.gz (poora clone
  `.git` ke sath) -> single file copy to `T:/OKTIMAS_REPOS/<owner>__<repo>.tar.gz`
  -> exact size verify (visibility poll).
- Driver: `scripts/clone_to_T_tar_2026-12-23.py` (resumable, URL overrides,
  LFS-skip fallback, T-mount guards; manifest
  `docs/repo_queue_parts/clone_T_manifest_2026-12-23.jsonl`).
- ag-grid (1.02GB tar) chunked: `scripts/ag_grid_chunked_upload_2026-12-24.py`
  — 8 x 128MiB parts (`ag-grid__ag-grid.part00..07`) + manifest
  `ag-grid__ag-grid.tar.gz.parts.json` (sha256 + reassemble: sort parts, concat).

### Final audit (2026-12-24, scripts/verify_cad690_final_2026-12-23.py)
- **690 total = CLONED_DIR 624 (D:/OKTIMAS_REPOS etc.) + CLONED_TAR 64
  (T:/OKTIMAS_REPOS: 63 tar.gz + ag-grid chunked 8 parts) + DEAD 1
  (islamic-network/api.aladhan.com — GitHub 404) + BLOCKED 1
  (rowanz/hellaswag — DMCA 403) — MISSING 0.**
  Report file: docs/repo_queue_parts/cad690_final_audit_2026-12-23.txt
- Substitutions (upstream 404, GitHub API verified 2026-12-20/23):
  - zolko-123/FreeCAD_Assembly4 -> leoheck/FreeCAD_Assembly4.1
  - RADIUSdesk/radiusdesk -> RADIUSdesk/rd
  - OpenLoyalty/OpenLoyalty -> kwarambatendai/openloyalty
  - scikit-fem/scikit-fem -> kinnala/scikit-fem
  - webis-de/resiliparse -> chatnoir-eu/chatnoir-resiliparse
  - AI4Bharat/IndicBART -> AI4Bharat/indic-bart
- LFS-skip (upstream LFS object 404): alibaba/ROLL (`geneval/test.jsonl`
  object missing on GitHub LFS server) — clone pointer files ke sath complete.
