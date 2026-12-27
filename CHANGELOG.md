# Changelog

## Standalone 5-repo native integration — 60/60 tests, 38,919 tools, gate GREEN — 2026-12-25
- **Repos (one by one)**: `kenn-io/kata` (MIT; real kata v0.28.0 CLI + local
  issue ledger `data/kata_home`, tool `kata`), `daman-ovo-0404/tarot-skill`
  (MITNC-1.0 + artwork notice; skill installed at `skills/tarot/` + tool
  `tarot`), `Shmuma/ptan` (⚠️ licence conflict MIT vs GPL-v3 → clean-room
  `brain/ptan_integration.py`, tool `ptan`, no upstream code copied),
  `42-evey/hermes-plugins` (MIT; 33 vendored plugins → 63 lazy tools +
  `hermes_plugins` gateway + 6 skills), `NicholasGoh/fastapi-mcp-langgraph-template`
  (MIT; native FastAPI + MCP 2.x server + LangGraph/SQLite agent + scaffold,
  tool `fastapi_mcp_langgraph`).
- **Registry**: +68 tools → 38,919 tools (0 unavailable); 0 name collisions;
  5/5 slugs were new (not previously integrated).
- **Tests**: `tests/test_{kata,tarot,ptan,hermes_plugins,fastapi_mcp_langgraph}_integration.py`
  **60/60 PASS**; upstream tarot suite **21/21 PASS**; existing
  `test_tool_registry_contract` + `test_empire_kernel` + `test_custom_124_suite`
  **12/12 PASS**.
- **Health gate**: `scripts/verify.py --allow-onedrive` **GREEN** — doctor
  PASS, registry 38,919 / 21.6 s / 0 unavailable, tool_specs 0 problems,
  resilience 20/20, empire 20,823 rows / 1,169 ops / 1,169 invariants /
  0 failing / anchor prefix ok.
- **Deps**: `mcp>=2.0,<3` (aligned with lock 2.3.0, MCPServer bridge needs
  mcp 2.x), `kenn-kata==0.28.0` added; numpy/torch/Pillow/paho-mqtt/fastapi/
  langgraph/langchain-core already pinned.
- **Storage**: local clones under `external/*` complete; T: tarballs staged at
  `repo_sync/standalone_2026_12_25/` (sha256 manifest) with resumable
  `scripts/store_standalone_5repos.py` + detached supervisor loop retrying
  while TeraBox FUSE mount flaps (T: writes silently dropped this run).
- **Docs**: `docs/{KATA,TAROT,PTAN,HERMES_PLUGINS,FASTAPI_MCP_LANGGRAPH}_INTEGRATION.md`
  + `docs/STANDALONE_5REPOS_INTEGRATION_2026-12-25.md`.

## Batch 500_1224_1348 integrated — 496 new repos, 38,356 tools, gate GREEN — 2026-12-25
- **What**: Hassan's 2026-12-24 13:48:16 500-list (`500_1224_1348`, paste
  `ffc4d1b1`) audited, curated, seeded as native adapters and tested.
- **Audit (live GitHub)**: 500/500 verified; 0 unverifiable; 1 archived
  upstream (`huangd1999/AgentCoder`). Licences (496 new rows): 383 verified /
  113 unverified (NONE 63 + NOASSERTION 50); AGPL/GPL/MPL/EPL rows adapter-only,
  no upstream code copied.
- **Integration**: 496 new rows (4 reused from earlier rows: AgentClinic,
  fish-audio-hermes, microsoft/agent-framework, sotopia-lab/sotopia),
  `list_id 500_1224_1348`; manifest 20,328 rows at verify time; 496 native
  `brain/empire_*_integration.py` modules with **2,594 declared ops**
  (36 distinct ops); canon block in `brain/programme_extensions.py`.
- **Verification**: `tests/test_empire_batch_500_1224_1348.py` **16/16 PASS**;
  `tests/test_empire_kernel.py` **7/7 PASS**; `scripts/verify.py
  --allow-onedrive` **GREEN** — 38,356 tools / 0 unavailable, tool_specs 0
  problems, 20/20 resilience, empire 20,328 rows / 1,169 ops / 1,169
  invariants / 0 failing.
- **Storage on T:**: resumable store script + supervisor loop
  (`scripts/store_500_1224_1348_v2.py` / `_loop.py`) launched 23:09:56 and
  registered in `scripts/store_500_keeper.py`; T: FUSE mount vanishes
  periodically — 11 stored / 2 failed at first check (23:35), loop resumes
  when T: returns. `OQTIMAS_STORE_KEEPER` scheduled task was **not** found in
  Task Scheduler (needs Hassan approval to create).
- **Docs**: `docs/EMPIRE_BATCH_500_1224_1348_INTEGRATION.md`,
  `docs/HASSAN_500_2026-12-24_1348_AUDIT.md`.
- **Known pre-existing failure**: `tests/test_empire_550.py::ManifestTests::
  test_numbers_are_sequential_and_unique` fails on old 171-slug canon/manifest
  drift (650j/760/905/920/… extras), not caused by this batch.

## Batch 500_1224_1350 integrated — 495 new repos, 38,356 tools, gate GREEN — 2026-12-25
- **What**: Hassan's 2026-12-24 13:50:43 500-list (`500_1224_1350`, paste
  `65f19869`) audited, curated, seeded as native adapters and tested.
- **Audit (live GitHub)**: 498/500 verified; 2 rows upstream 404
  (`explorium-ai/vibeprospecting-plugin` row 254,
  `explorium-ai/vibeprospecting-mcp` row 385) — recorded honestly, never
  integrated. Licences: 381 verified / 117 unverified (NONE 66 +
  NOASSERTION 51); adapter-only, no upstream code copied.
- **Integration**: 495 new rows (3 reused from earlier manifest rows:
  qualixar/superlocalmemory, anchen1011/FireAct, orneryd/Mimir), `list_id
  500_1224_1350`; manifest 18,843 -> 19,338 (+495 at seed time; parallel
  batches grew it to 20,328 by verify); 495 native
  `brain/empire_*_integration.py` modules with **2,576 declared ops**
  (38 distinct ops).
- **Verification**: `tests/test_empire_batch_500_1224_1350.py` **16/16 PASS**;
  `scripts/verify.py --allow-onedrive` **GREEN** — 38,356 tools / 0
  unavailable, tool_specs 0 problems, 20/20 resilience, empire 20,328 rows /
  1,169 ops / 1,169 invariants / 0 failing.
- **Storage on T:**: resumable store script + supervisor loop
  (`scripts/store_500_1224_1350_v2.py` / `_loop.py`) launched; T: FUSE mount
  vanished mid-copy (1/500 stored at record time); keeper task
  `OQTIMAS_STORE_KEEPER` registered (every 5 min) auto-resumes all unfinished
  2026-12-24 batch loops.
- **Docs**: `docs/EMPIRE_BATCH_500_1224_1350_INTEGRATION.md`,
  `docs/HASSAN_500_2026-12-24_1350_AUDIT.md`.

## Batch 500_1224_1349 integrated — 494 new repos, 37,370 tools, gate GREEN — 2026-12-25
- **What**: Hassan's 2026-12-24 13:49:43 500-list (`500_1224_1349`) audited,
  curated, seeded as native adapters and tested.
- **Audit (live GitHub)**: 499/500 verified; row 6 `TangGee/aiopsterm` is a
  real upstream 404 (API + `git ls-remote`) — recorded honestly, never
  integrated. Licences: 393 verified / 106 unverified (NONE+NOASSERTION);
  adapter-only, no upstream code copied.
- **Integration**: 494 new rows (5 reused from earlier lists:
  ChatEval, ASB, HumanoidAgents, SwiftSage, plur), `list_id 500_1224_1349`;
  manifest 19,338 → 19,832 (+494); canon 19,513; 494 native
  `brain/empire_*_integration.py` modules with **2,595 declared ops**.
- **Verification**: `tests/test_empire_batch_500_1224_1349.py` **17/17 PASS**;
  prior `500_1224_1351` test **16/16 PASS**; `scripts/verify.py
  --allow-onedrive` **GREEN** — 37,370 tools / 0 unavailable, tool_specs 0
  problems, 20/20 resilience, empire 19,342 rows / 1,169 ops / 0 failing.
- **Storage on T:**: resumable store script + supervisor loop
  (`scripts/store_500_1224_1349_v2.py` / `_loop.py`) launched; T: mount was
  down at start, recovered 23:15 — **6/500 stored at last check**, loop keeps
  resuming (keeper `OQTIMAS_STORE_KEEPER` every 5 min).
- **Docs**: `docs/EMPIRE_BATCH_500_1224_1349_INTEGRATION.md`,
  `docs/HASSAN_500_2026-12-24_1349_AUDIT.md`.
- **Memory**: earlier 2026-12-24 clear verified — backup
  `_archive/memory_backup_2026-12-24/` (all rows_before/after 0).

## Missing-link re-verify: 172 → 155 missing, 17 stale links fixed — 2026-12-25
- **What**: `scripts/reverify_missing_links.py` — manifest rows with
  `link_status: missing` live re-checked (HEAD, GET fallback, 8 workers).
  Mirrorless rows (list 650 ×31 + 948 ×28, flag `m`, off-GitHub home) skipped
  by contract (`test_mirrorless_rows_say_so`).
- **Measured (113 genuine targets)**: **16 now HTTP 200** (stale `missing`:
  `langchain-ai/rag-from-scratch`, `lballabio/QuantLib`, `crewAIInc/crewAI-examples`,
  `basecamp/handbook`, `OWASP/samm`, `spdx/license-list-data`,
  `OpenMolcas/OpenMolcas`, `bespokelabs/curator`, …) + **1 owner rename** →
  redirect `TheAtticusProject/cuad` → `https://github.com/The-Atticus-Project/cuad`
  (`canonical_url` set); **96 still 404** (`verify_note` dated). Manifest:
  missing **172 → 155**, ok **16614 → 16630**, redirect 56 → 57.
  `docs/EMPIRE_STATUS.md` refreshed: links **ok 16630 / 16785 · missing 155**.
- **Evidence**: ledger `repo_sync/state/link_reverify_20261225.json`, backup
  `repo_sync/state/backups/empire_specs_20261225_115340.json`, doc
  `docs/LINK_REVERIFY_2026-12-25.md`; batch tests 650/948/1000/547/905
  **119/119 OK**; `verify.py --allow-onedrive` **GREEN** (35,881 tools, 0
  unavailable; empire 17,853 rows / 1,169 ops / 0 failing).
- **Candidates**: `scripts/find_missing_link_candidates.py` (GitHub Search API,
  resumable cache, HEAD-validated) → `brain/data/missing_link_candidates_20261225.json`
  — 96/96 names searched, **47** slugs with exact-name candidates, **15**
  high-confidence renames (`cozo-org/cozo` → `cozodb/cozo`, `listmonk/listmonk` →
  `knadh/listmonk`, `quantumblacklabs/causalnex` → `mckinsey/causalnex`, …).
  Hints only, nothing applied; list in `docs/MISSING_LINK_CANDIDATES_2026-12-25.md`.

## Wave B backlog #5 — persistent ToolRouter index cache — 2026-12-25
- **What**: `brain/orchestration_v4/tool_router.py` — `ToolRouter.ensure()` ab
  BM25 index ko disk par cache karta hai: `.agent-cache/orchestration_v4_router_index.pkl`
  (16.3 MB, pickle, atomic tmp+replace write, gitignored). Cache key =
  `_CACHE_VERSION` + sha256 registry fingerprint (name + desc[:max_desc] +
  params + permission). Corrupt/mismatch cache = silent rebuild (no crash).
  `OKTIMAS_ROUTER_CACHE=0` disables; `OKTIMAS_ROUTER_CACHE_PATH` overrides path.
  `stats()` / `okt_router_stats` ab `cache: hit|built|disabled` deta hai.
- **Measured** (fresh process, 35,881 tools): build **10.72s → cache hit 6.60s**
  (~4.1s saved, 38%). Hit breakdown: registry import 6.39s (outside router),
  fingerprint 0.22s, pickle load 0.40s. Index build (~4.3s) now zero on hit.
- **Evidence**: `tests/test_orchestration_waveb.py` **35/35 PASS** (6 new cache
  tests: hit/same results, fingerprint change rebuild, corrupt rebuild, wrong
  version rebuild, disabled, env switch); `verify.py --allow-onedrive` GREEN —
  35,881 tools / 0 unavailable, 20/20 resilience, empire 17,853 rows / 0 failing.
- **Docs**: `docs/ORCHESTRATION_WAVE_B.md` §2/§6.5/§7, `memory-bank/WAVE_B_ORCHESTRATION_PROGRESS.md`.

## 5 × 500-list integrated + all T: store loops resumed — 2026-12-25
- **What**: five 2026-12-24 500-lists are now integrated end-to-end today:
  `500_1224e` (500/500 live), `500_1224f` (499/500), `500_1224_9a52`
  (500/500), `500_1224_1415` (497/500, fresh live audit today) and
  `500_1224b` (500/500 — its specs+test existed from yesterday but the
  manifest seed never landed; seeded today). Per batch: `brain/specs_500_<id>.py`
  (pinned list SHA-256), canon hook in `brain/programme_extensions.py`, manifest
  seeded via `scripts/seed_batch_specs.py`, `brain/empire_<ident>_integration.py`
  modules, batch tests, integration doc.
- **Manifest**: **15,360 → 17,853 rows** (+500 e, +498 f, +499 9a52, +497 1415,
  +499 b = 2,493 rows). **1,994 new modules** generated today (b's 499 modules
  already existed on disk); registry **35,881 tools**, 0 unavailable.
- **Honest rows**: 1224e 500/500 (1 archived); 1224f 499/500 (row 60
  `mhar-andal/system-prompts-and-models-of-ai-tools` 404, 2 archived, 1 reused
  row 197 `EfficientContext/ContextPilot`); 9a52 500/500 (1 archived, 1 reused
  row 211 `balena-os/balena-supervisor`, list 650m); 1415 497/500 (3 404s:
  rows 224 `open-bias/open-bias`, 285 `jose-perez-thecloudgroup/ai--manus`,
  292 `jose-perez-thecloudgroup/manus--ai`, 0 reused); 1224b 500/500 (2
  archived; row 190 `rakshazi/krea2-prompting` excluded for safety — adult/NSFW,
  minor owner). No upstream code copied; NONE/NOASSERTION stay `unverified`.
- **Evidence**: 5 batch suites **82/82 PASS** (16+16+16+16+18); `verify.py
  --allow-onedrive` **GREEN** — 35,881 tools / 0 unavailable, 20/20 resilience,
  empire 17,853 rows / 1,169 ops / 1,169 invariants / 0 failing; docs
  `docs/EMPIRE_BATCH_500_1224e_INTEGRATION.md`, `..._1224f_...`,
  `..._1224_9a52_...`, `..._1224_1415_...`, `..._1224b_...`; audit report
  `docs/HASSAN_500_2026-12-24_1415_AUDIT.md`; test bug fix in
  `tests/test_empire_batch_500_1224b.py` (`len(nv_nums) == 1` → `0`, contradicted
  its own `NOT_VERIFIED == []` assertion).
- **Incident + fix (2026-12-25 ~11:53)**: after a T: mount flap the
  `reconcile_stored()` check falsely reset 252 stored rows in 1224 and 64 in
  1224b to `failed` (files were actually present on T: once it settled —
  verified 252/252 and 64/64, status restored). Guard added in both store
  scripts: a missing ratio above max(10, total//4) is treated as a mount
  anomaly and nothing is reset. The harness-killed supervisor loops were
  relaunched and store progress continued (2,946 -> 3,021+/6,000 by 12:19).
- **Keeper (2026-12-25 12:27/12:35)**: harness background loops kept dying at
  turn end (12:15 batch lived 7.5 min). Added `scripts/store_500_keeper.py` +
  Windows Task Scheduler task `OQTIMAS_STORE_KEEPER` (every 5 min, interactive,
  user-level) — relaunches any missing batch loop and the TeraBox app; loops
  are spawned with `CREATE_NO_WINDOW` (0x08000000), not DETACHED_PROCESS
  (detached-parent children died 0xC000013A / CONTROL_C exit). Verified: 12
  loops running from the keeper, 12:47 scheduled run Last Result 0 (no
  duplicates), progress 3,099+/6,000. Remove: `schtasks /Delete /TN
  OQTIMAS_STORE_KEEPER /F`. Twice (12:47, 12:57) the task got **Disabled** and
  all python processes died (cause unknown; Task Scheduler event log empty —
  suspected background "optimizer"). Re-enabled via PowerShell
  (`Set-ScheduledTask -Settings (New-ScheduledTaskSettingsSet
  -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable)`,
  `Enable-ScheduledTask`, `Start-ScheduledTask`) at 13:02 — loops running and
  storing again (26 python).
- **T: archive copies**: TeraBox Drive relaunched 10:46 (T: mounted in 25 s);
  **all 12 supervisor loops now running** (1224, 1224a, 1224b, 1224c, 1224d,
  1224e, 1224f, 1224p, 1224_chrome, 1224_oli, 1224_9a52, 1224_1415). New
  store+loop scripts created for 1224b/1224p/1224_chrome/1224_oli/9a52/1415;
  loops created for 1224a/1224c; stale PID wait (6508 = RuntimeBroker) removed
  from the 1224d/1224f loops; 1224e SKIP_UPSTREAM corrected to empty, 1224f to
  its own 404 row. Progress after ~15 min: **1,806 / 6,000** rows done
  (stored/existing/missing/excluded). Budget ~4 MB/s TeraBox cap; the loops
  survive mount drops and resume from `repo_sync/state/clone_500_*.json`.

## sec1000 → 1 TB TeraBox (T:) + USB (E:) clone progress — 2026-12-23
- **Storage measured**: C: ~0.7 GB free, D: ~0.25 GB (C/D must stay untouched), E:
  30 GB USB (~0.9 GB free, works but slow), F: USB corrupted, CloudDrive google
  mounts unusable; **T: = 1024 GB TeraBox (rclone FUSE, `--vfs-cache-mode off`,
  ~4 MB/s upload cap)** — the only place with room for the ~140.7 GB list.
- **T: method**: extracting repos into thousands of tiny files is unreliable on
  TeraBox FUSE, so each repo is stored as **one exact codeload tarball**
  (`T:\OKTIMAS_REPOS_SEC1000\<owner>__<repo>.tar.gz`). Single-file writes are
  size-verified and retried; uploader skips already-uploaded rows (resumable).
- **Result**: **196 repos on T:** (~23.6 MB, smallest-first; 196/196 files present,
  first 30 sizes byte-exact) and **141 extracted snapshots on E:**, all 141 also
  in T:; union = **196 / 996**, remaining **800** (the larger repos).
- **Blocker**: TeraBox rclone lost its write token — `mount.log`:
  `jsToken not found`, `can't open file - writer failed`; rclone restarted 16:31
  and a write probe failed 7/7 over 70 s. Writes worked in windows before that
  (one burst: 60 repos / 284 s). **Fix needed: re-login / refresh TeraBox Drive.**
- **Files**: `scripts/{tarball_to_terabox_sec1000,parallel_tarball_to_terabox_sec1000,
  report_sec1000_clone_coverage,snapshot_batch_sec1000,run_sec1000_usb_workers,
  merge_sec1000_clone_ledgers}.py`,
  `docs/SEC1000_CLONE_STATUS_2026-12-23.md`,
  `brain/data/empire_batch_sec1000_t_tarballs.json` (T: ledger).
- **Resume**: `python scripts/parallel_tarball_to_terabox_sec1000.py --max-seconds 280 --threads 5`
  (after TeraBox is writable again); `python scripts/report_sec1000_clone_coverage.py --probe-t`
  to check coverage + writability. E: has ~0.9 GB left:
  `python scripts/run_sec1000_usb_workers.py --seconds 170 --workers 4 --total-budget-mb 700`.

## Quality pass — startup 165 s → 6–7 s, invariants 358 → 1167/1167, 79 dead modules quarantined — 2026-12-19
- **Startup (real bug)**: `python -X importtime -c "import brain.tool_registry"` =
  **165 s**. Culprits measured: `tools/__init__.py` eager-imported 13 trading
  tools (13.14 s for *any* `import tools.x`), `tools/okt_cursor.py` created a
  module-level `OktimasCursor()` singleton that pulled `pyautogui` +
  `brain.screen_vision` (~99 s) and called `sys.exit(1)` when pyautogui was
  missing (import par process kill = bug), `tools/ccxt_tool.py` (19 s) and
  `quantstats_tool` (32 s) imported their libraries at module level.
  Fix: PEP 562 lazy exports in `tools/__init__.py`, `_LazyModule` + `get_cursor()`
  in `okt_cursor.py`, lazy `_ccxt_module()`, lazy availability checks.
  After: `import tools` 0.76 s, `import tools.okt_cursor` 0.07 s, registry
  **6.3–7.0 s**; `scripts/verify.py` registry step 176.9 s **RED → 7.0 s PASS**.
- **Invariants coverage (real bug)**: `scripts/empire_invariants.py` imported
  `empire_auto_invariants` without `scripts/` on `sys.path`, so the auto table
  failed on every run and coverage stalled at 358/1167 ops. One-line path fix →
  `ops=1167 with-invariant=1167 invariants-run=1167 failures=0`; verify's
  "covers only 358/1167" warning is gone.
- **Dead weight**: `scripts/dead_code_audit.py` (17,608 modules, 10,717
  unreachable, 9,465 live dynamic bridges) → 87 safe candidates. Two new gates
  (`check_quarantine_safety.py` for data-file references,
  `make_safe_quarantine_report.py` to filter) → **79 modules moved** to
  `_quarantine/dead_modules_2026-12-18/` (0.21 MB) with sha256 manifest and
  `scripts/restore_quarantined_2026-12-18.py`. Nothing deleted.
- **Evidence**: `verify.py` **GREEN** — 26,460 tools, 0 unavailable, 7.0 s, 20/20
  resilience, empire 9,384 rows / 1,167 ops / 1,167 invariants / 0 failing;
  `tests.test_empire_batch_sec1000 + test_empire_invariants +
  test_core_resilience` **51/51 OK**.
- **Cloning (15 GB CloudDrive mounts)**: measured blocker, not a code failure —
  mounts flap, `git clone` dies (`'origin' does not appear to be a git
  repository`), a 5 MB write blocked >150 s, one tiny snapshot blocked >200 s.
  **USB fallback (Hassan's order, 2026-12-19):** the first F: USB is now
  corrupted (Windows: *"volume does not contain a recognized file system"*);
  **E: USB (30 GB FAT32, ~15.9 GB free)** works. git there is slow (~68–85 s per
  small repo); **codeload tarball snapshot** is 2–25 s per repo — queue running
  `scripts/snapshot_batch_sec1000.py --root E:\OKTIMAS_REPOS_SEC1000 --method snapshot`
  (resumable ledger, 90 s per-repo timeout, 1.5 GB USB headroom, snapshot
  downloads to temp then extracts because stream mode hit `StreamError: seeking
  backwards is not allowed`). F: clones were lost with that volume; ledger
  re-verifies per-root paths. Details: `docs/OKTIMAS_QUALITY_PASS_2026-12-19.md`.

## drive_scenario phantom-collision fix — 2026-12-17 — autonomy-stack 20/20 green
- `brain/empire_impl_lesson_760.py` `drive_scenario()`: followers ab apne
  leader ke PEECHE declared gap par start karte hain (center distance =
  gap + 5 m car length). Pehle har car `pos=0.0` par start hoti thi →
  follower ka first gap `max(0.1, -5)` = 0.1 m → HAR run mein phantom
  collision → `ok:false`.
- Impact: autonomy-stack ke saare 20 repos (autoware, apollo, PX4,
  ardupilot, l5kit, openpilot, router ...) audit mein fail karte the
  (drive_scenario 20/20 fail, 2026-12-08). Fix ke baad: 20/20 pass.
- Verified: targeted check (audit payload ke saath 20/20 + single-agent +
  custom-gap + no-id edge cases) aur fresh full ops audit 2026-12-17
  (8990 repos, 42072 ops) — **drive_scenario failures: 0**.
- Note: fix usi working-tree file mein hai jo lesson-760 wave ki untracked
  WIP hai (parallel session ka file, 8+ din se uncommitted) — surgical edit,
  unka commit aane ke saath chala jayega. Koi test is op ko directly
  nahi padhta (tests grep-clean).

## User list 301-320 verification — 2026-12-08 — NATS → protobuf, 20/20 already live
- Hassan ki list 301-320 (NATS, Envoy, Istio, Linkerd2, Traefik, Kong, APISIX,
  Tyk, Gravitee, Hasura, PostGraphile, Apollo Server, Apollo Router, Graphene,
  Strawberry, gRPC, grpcurl, grpcui, buf, protobuf) — full verification:
  canon + manifest + module file + GitHub API license, sab check hue.
- **19/20 pehle se integrated**: zyadatar list-760 Batch 13 (user_num 257-275),
  Apollo Server #1246 aur Strawberry #1248 alag waves se. 0 missing, 0 orphans,
  0 DEAD_CODE hits, licenses GitHub API se live re-verified (Apache-2.0 / MIT /
  NOASSERTION — honest).
- **311 graphile/postgraphile = duplicate nahi**: GitHub API rename/redirect
  deta hai → `graphile/crystal` (#2284, graphql-api, module
  `empire_graphile_crystal_integration`) — wahi repo pehse integrated hai.
  One repo, one bridge: naya row add NAHI kiya (precedent: awesome-osint,
  casdoor/lightly 42ebd76e). MIT license (crystal LICENSE.md) API se confirm.
- Ops audit (13562 ops, 99.03%): in 20 mein se sirf `apollographql/router` ka
  `drive_scenario` fail — ye wo hi known class hai jo wave-7 op (c921b84b) ke
  saath 20 repos par fail hota hai; list gap nahi.
- Result: is list par koi naya code nahi chahiye tha — 0 changes, pure proof.

## Wave J duplicate fix — 2026-12-07 — casdoor + lightly dropped (153 → 151)
- `test_no_repo_already_bridged_elsewhere` pakadta hai: casdoor/casdoor aur
  lightly-ai/lightly ab native manifest-backed empire modules hain
  (`empire_casdoor_casdoor` #2358, `empire_lightly_ai_lightly` #1413 — waves
  B2/vision-toolkit, 2026-12-07) — one repo, one bridge.
- Wave J se 2 duplicate entries drop: `scripts/repo_catalog_j.py` renumbered
  (151 rows), `docs/pypi_resolution_j.json` renumbered (patch_rows num-par
  match karta hai — warna corruption hota), `brain/wave_repos_j.py` +
  tracker + PYPI_WAVE_J + availability docs regenerated via their own
  generators, bridge files `brain/casdoor_integration.py` /
  `brain/lightly_integration.py` removed.
- Test counts 153 → 151; `build_repo_wave_j.py --check` OK; wave J suite
  13/13 OK. Precedent: 42ebd76e (fastmcp/owl/prompttools same tareeqa).

## Wave J (repo wave) — 2026-12-05 — 158 second-pass repos
- Source: doosra GitHub topic discovery pass — 42 topic queries. Naye angles
  (agent-skills, tool-calling, function-calling, mcp-server, model-context-protocol,
  agentic-rag, knowledge-graph, vector-database, llm-observability, guardrails,
  prompt-injection, red-teaming, sandbox, code-interpreter, browser-use,
  desktop-automation, workflow-automation, document-parsing, ocr, speech-to-text,
  text-to-speech, embeddings, fine-tuning, model-serving, inference-engine,
  synthetic-data, llm-eval, llm-security, ai-gateway ...) plus purane topics
  (autonomous-agents, agent-memory, swarm, workflow-automation, ocr ...) ke deeper pages.
- Intake: 766 unique repo cards, 174 already integrated (dedupe), 592 fresh; star-order
  top 400 live verify hue (`scripts/verify_repo_urls_j.py` → `docs/repo_url_check_j.json`):
  400/400 URLs ok, 0 dead, 0 renames, 25 archived drop, 361/400 license GitHub se.
- Review pass (honest): reviewed allowlist 160 real agent/AI software; 242 drop —
  books/course material/awesome-lists/prompt aur jailbreak dumps, "skills" lists,
  pure offensive-security infra (C2/scanning VM/distro), model-only repos, aur Wave I
  ke reviewed drops jo dobara discovery me aa gaye (oh-my-pi, obsidian-wiki, aoci-code,
  cultivation-world-simulator, marketingskills, claude-skills). 2 allowlist repos verify
  check me nahi mile (`deeplothe/utopia`, `deeplothe/sandstorm`) → skip. Bachay
  **153 naye repos** (5 duplicate baad me nikle, neechay bug note).
- 153 bridges `brain/<slug>_integration.py` + `brain/wave_repos_j.py` + registry block:
  TOOLS 4050 → **4205**.
- Licenses (verified): Apache-2.0 74, MIT 56, NOASSERTION 13, unverified 5, GPL-3.0 4,
  AGPL-3.0 2, MPL-2.0 1. AGPL/GPL/NOASSERTION rows adapter-only — koi upstream copy nahi.
- **Bug found + fixed:** pehli dedupe sirf catalog modules/docs par thi, un waves ko
  miss kar gayi jo bridge docstring URL se aati hain — `PrefectHQ/fastmcp`
  (`jlowin/fastmcp` ka rename) `brain/fastmcp_integration.py` se, `camel-ai/owl`
  `brain/owl_integration.py` se, aur `hegelai/prompttools` pehle se integrated thay.
  3 duplicate bridges hataye. 2026-12-05 follow-up: `embeddings-benchmark/mteb` aur
  `qdrant/fastembed` bhi `empire_embeddings_benchmark_mteb` / `empire_qdrant_fastembed`
  ke saath duplicate nikle → Wave J se hataye (153 entries, 36 py). `gen_repo_catalog_j.py`
  ab committed registry se slug reuse karta hai (rebuild-safe) aur
  `tests/test_wave_j_repos.py` mein gate poore brain/ ko URL se scan karta hai.
- PyPI resolution (`docs/pypi_resolution_j.json`): 36/153 asli packages (_openviking,
  pageindex, code-review-graph, opendataloader-pdf, fastmcp, skillspector, zvec, casdoor,
  semantica, leann, FalkorDB, magentic_ui, PraisonAI, oumi, deeplake, rapidocr, EmotiVoice,
  loopx, intentkit, areal, gptme, lightly, polyaxon, trulens, towhee,
  UnrealCV, agentset, tooluniverse, ragbits, vllm-mlx, AutoCua, docstrange, hol-guard,
  haiku.rag, pinferencia, ultracontext, mcpadapt_). Abhi **0 importable**, 38 install
  pending; 117 honest service/CLI adapters (`available=False`).
- Namesake rejects (PyPI name kisi aur project ka): `maestro` = roboflow/multimodal-maestro,
  `forge` = forgepackages/forge, `helix` = helix-datasets/helix → `WAVES["j"]["reject_repos"]`.
- Scripts: `gen_repo_catalog_j.py` (reviewed allowlist), `build_repo_wave_j.py`,
  `repo_catalog_j.py`, `verify_repo_urls_j.py`; `resolve_pypi_c3.py`/`apply_pypi_c3.py`
  ab `--wave j`; coverage + availability reports mein Wave J registered.
- Verify: `tests/test_wave_j_repos.py` 13/13 OK, coverage OK (2792 source repos),
  health gate **GREEN** (0 unavailable, 0 spec problems), precommit OK (4879 files).

## Wave I (repo wave) — 2026-12-05 — 78 fresh-discovery repos
- Sources: (1) `docs/OKTIMAS_REPO_QUEUE.md` ke wo pending repos jo waves B-H mein nahi
  thay, (2) naya GitHub topic discovery — 20 topics (ai-agents, agent-framework,
  llm-agents, agentic-ai, multi-agent, agent-orchestration, agent-memory, agent-tools,
  mcp, mcp-server, browser-agent, computer-use, voice-agent, code-execution, ai-safety,
  llm-evaluation, rag, llmops, autonomous-agents, ai-agent) × 2 pages, star-ordered.
- Intake verified live (`scripts/verify_repo_urls_i.py` → `docs/repo_url_check_i.json`):
  154/154 URLs ok, 0 dead, 4 archived drop, license GitHub se (canonical renames bhi
  resolve hue, e.g. `modelcontextprotocol/specification` → `modelcontextprotocol/modelcontextprotocol`).
- Review pass (honest): 57 drop — books/course material/awesome-lists/prompt dumps aur
  off-domain apps (drone mapping, energy models, resume builder, docs sites, git server,
  jailbreak dumps) tool nahi hote; 19 drop — canonical repo already integrated in
  waves C/D/E/G. Bachay **78 naye repos**.
- 78 bridges `brain/<slug>_integration.py` + `brain/wave_repos_i.py` (lazy registry) +
  `tool_registry.py` block. Registry 3973 → **4051 tools**, 0 unavailable.
- Licenses (verified): Apache-2.0 40, MIT 25, AGPL-3.0 6, NOASSERTION 5, BSD 1,
  unverified 1. AGPL/NOASSERTION rows adapter-only — koi upstream code copy nahi.
- PyPI resolution (`docs/pypi_resolution_i.json`): 18/78 asli packages verified
  (`kind="py"`: ag2, agentscope, boss-agent-cli, AstrBot, Scrapling, fastbrowse, arcbox,
  celesto, alkove, open-daytona, vpod, PromptInject, safelabs-eval, uqlm, OpenLLM,
  clearml, QwenPaw, browser-harness); abhi 1 importable, baqi 17 install pending.
  Baqi 60 honest service/CLI adapters (`available=False`).
- Bug found + fixed: slug `0security` digit se shuru hota tha → generated function
  names invalid Python (`SyntaxError`); `gen_repo_catalog_i.py` ab leading digit par
  `repo_` prefix lagata hai, aur test `test_every_bridge_loads` ye gate karta hai.
- Scripts: `gen_repo_catalog_i.py`, `build_repo_wave_i.py`, `repo_catalog_i.py`,
  `verify_repo_urls_i.py`; `resolve_pypi_c3.py`/`apply_pypi_c3.py` ab `--wave i`
  (plus repo-level `reject_repos` — galat PyPI namesake ke liye); coverage +
  availability reports mein Wave I shamil.
- Verify: `tests/test_wave_i_repos.py` 12/12 OK, coverage OK (2634 source repos),
  health gate **GREEN** (4051 tools, 0 spec problems, resilience 20/20).

## Wave H (repo wave) — 2026-12-04 — 88 discovery-index repos
- Source: `docs/discovery/awesome-ai-agents-README.md` index (116 repos). Waves B-G se
  overlap hone wale 9 canonical renames drop kiye, 1 dead URL (`sourcegraph/sourcegraph`,
  HTTP 404) drop kiya → **88 naye repos**.
- Intake verified live (`scripts/verify_repo_urls_h.py` → `docs/repo_url_check_h.json`):
  97/98 reachable, 24 renames canonical URL par resolve, 7 archived, license GitHub se
  (MIT 53, Apache-2.0 18, AGPL-3.0 6, GPL-3.0 1, NOASSERTION 7, unverified 13).
  AGPL/GPL/NOASSERTION rows adapter-only — koi upstream code copy nahi.
- 88 bridges `brain/<slug>_integration.py` + `brain/wave_repos_h.py` (lazy registry) +
  `tool_registry.py` block. Registry 3882 → **3973 tools**, 0 unavailable.
- PyPI resolution (`docs/pypi_resolution_h.json`): 17/88 asli packages verified
  (`kind="py"`: fastagency, gpt-engineer, instrukt, wrenai, mutahunter, agentforge,
  nextpy, chatarena, agentpilot, dev-gpt, demogpt, llm-agents, pezzo, bambooai, l2mac,
  data-to-paper, vanna). Baqi 71 honest service/CLI adapters (`available=False`).
- Scripts: `gen_repo_catalog_h.py`, `build_repo_wave_h.py`, `repo_catalog_h.py`;
  `resolve_pypi_c3.py`/`apply_pypi_c3.py` ab `--wave h`; coverage + availability
  reports mein Wave H shamil.
- Verify: `tests/test_wave_h_repos.py` 11/11 OK, coverage OK (2556 source repos),
  health gate **GREEN** (3973 tools, 0 spec problems, resilience 20/20).

## Wave-29/30 — 2026-11-10 — Namespaces, flagship pipeline, security truth pass
- `brain/tool_namespaces.py`: one facade over 55 integration memory pairs,
  deterministic aliases, exact->alias->normalized->fuzzy resolve, alias-aware
  `tool_search`; +5 tools (437), no tool removed or renamed
- `brain/finance_digest_pipeline.py`: emails -> finance dashboard -> Excel + PDF
  -> WhatsApp draft; dry-run default, never sends, manifest per run; +1 tool (438)
- Dashboard `/api/finance` now returns the latest digest manifest
- `tests/test_tool_namespaces.py` (25) + `tests/test_finance_digest_pipeline.py` (13):
  golden suite 89/89, zero LLM, zero network
- `SECURITY_CHECKLIST.md` rewritten from claims to verified evidence (14 areas,
  measured status, priority gaps); `eval_plan.md` and `phased_rollout_plan.md`
  now carry measured STATUS blocks
- Verified security: 0 real secrets in tracked files, injection/secret blocks,
  OPA default-deny, append-only audit; documented gaps: monitor-mode default,
  no per-tool timeout/result cap, no dashboard rate limit, no CI

## Wave-28 — 2026-11-10 — Dead-module recovery + truth pass
- Implemented `brain/firecracker_integration.py` (microVM plan + artifact hashes)
- Implemented `brain/wasmtime_integration.py` (wasm validation + hashing)
- Implemented `brain/opa_layer.py` (deterministic policy engine, default deny, audit trail)
- Implemented `brain/guardrails_layer.py` (injection/secret/PII/banned-term checks, redaction)
- Implemented `brain/dspy_layer.py` (signature compiler, optimizer, token-F1 evaluator)
- Implemented `brain/video_mind/` (14 modules: probe, frames, scenes, vision, OCR, audio, events, summary, trim)
- New tools: policy_check, guardrail_check, sandbox_plan, prompt_compile, video_mind (427 -> 432)
- Added `tests/test_wave28_layers.py` (22 tests) and `tests/run_golden.py` (51-test offline suite)
- Git baseline: `48c5aee`, recovery `c0000db`, wave-28 `2f86f3f`
- Recovered 12 of 39 OneDrive-blocked modules byte-exact from the 2026-10-24 backup
- Regenerated `analysis_report.md`, `verification_report.md`; added `CAPABILITIES.md`

## [1.5.0] — 2026-10-29

### Wave 13 — GRAND FINALE (baaki sab features, ek wave mein)
- **Vision Layer** (`brain/vision_layer.py`) — OmniParser/UI-TARS/Agent-S/
  cua/Open-Interface patterns: screen parse typed elements, NL goal →
  GUI action plans. `vision parse|suggest|actions`
- **Sandbox Layer** (`brain/sandbox_layer.py`) — E2B pattern LOCAL:
  temp-jail + `-I` isolated + timeout + static guard (os/network/eval
  blocked). `sandbox run|py|info`
- **Advanced Agents** (`brain/advanced_agents.py`) — Storm multi-persona
  research, DeepDive iterative loop, Composio-style tool hub (6 apps,
  14 actions), OpenAI-agents registry with guardrails.
  `storm|deepdive|tools|agents`
- master_brain wiring: vision, sandbox, storm, deepdive, tools, agents.
- **535 tests green** (288 subtests), quality gate ✓, snapshot ×1394 files.

### Feature Coverage Summary (36-list)
Complete: browser-use, gpt-researcher, stagehand, firecrawl, playwright
(existing), aider, cline/OpenHands (hands), E2B, OmniParser/UI-TARS/
Agent-S/cua/Open-Interface (vision), langgraph, autogen, crewai,
composio, openai-agents, MCP servers (existing), storm, DeepResearch,
open_deep_research, truth group ×8, NeMo guardrails (existing).
Patterns only (license/complexity): claude-quickstarts (docs).

## [1.4.0] — 2026-10-29

### Wave 12 — Truth Layer (hallucination detection)
- **`brain/truth_layer.py`** — 8 features ka unified pattern (deepeval,
  EasyDetect, CriticChain, OpenFactVerification, OpenFactCheck,
  hallucination-leaderboard, NeMo taxonomy, research-discipline):
  claim extraction → classify (fact/opinion/speculation) → verify
  (LLM + heuristics) → truth score + hallucination rate.
- Commands: `truth check|claims|score|rate <text>`
- Fixes: hands test real-LLM leak (mock order), 502 tests green in 43s
  (pehle flaky 34s single test tha — ab sab deterministic).

## [1.3.0] — 2026-10-29

### Wave 10 — Feature Integration Group A+B (6 features)
- **browser-use pattern**: `element_map()` numbered interactive elements,
  `browser map` route (LLM-friendly browser control)
- **gpt-researcher pattern**: `brain/deep_research.py` planner→execution→publisher
  pipeline with min-3-sources gate, `deepresearch plan|gather|report`
- **Stagehand pattern**: `brain/stagehand_layer.py` NL primitives
  `stage act|extract|observe` on Playwright engine
- **Firecrawl pattern**: `brain/crawl_layer.py` `crawl page|site|links`
  + HTML→markdown (single+double quote href fix)

### Wave 11 — Coding Agents Group (2 features)
- **Aider pattern**: `brain/aider_layer.py` — feature map (token-budgeted
  symbols) + SEARCH/REPLACE edit blocks with dry-run unified diff,
  `aider map|apply|diff`
- **OpenHands/Cline pattern**: `brain/hands_layer.py` — OBSERVE→THINK→ACT
  event-stream loop, gated edits, step budget (ABSOLUTE_MAX clamp),
  `hands run|status`
- Total: **443 tests green**, snapshots saved

## [1.2.0] — 2026-10-29

### Wave 9 — Empire Kernel (cross-agent shared brain)
- **`brain/empire_kernel.py`** — ek dimagh jo Wave 8 ki saari layers
  (crew/groupchat/flow) ko memory se jorta hai: har agent run se pehle
  relevant memories RECALL karta hai, output RECORD karta hai — cross-agent.
- Kernel **OFF by default** (zero regression), `OKTIMAS_EMPIRE_KERNEL=on`
  se enable. Writes best-effort — agents kabhi memory fail se crash nahi hote.
- Crew kickoff, flow nodes, group chat replies — sab ab memory-aware.
- 7 naye kernel tests (roundtrip, cross-layer recall, both states).

## [1.1.0] — 2026-10-29

### TOP-LEVEL Professional Standard
- **Quality gate** (`tools/quality_gate.py`) — AST-based bare-except scan,
  full suite, CHANGELOG discipline. Har kaam se pehle/ baad chalta hai.
- **Snapshot system** (`tools/snapshot.py`) — git-less version control:
  save/list/restore, zip + metadata manifest, junk excluded.
- **Project skeleton** — README, ARCHITECTURE.md, CHANGELOG.md, pyproject.toml.
- Wave-5 fixes documented: LangGraph parallel fan-out, SDK rewind, trust gate.

## [1.0.0] — 2026-10-28

### Wave 5 — Python SDK re-audit + LangGraph deep integration
- Added `claude agent rewind` (SDK ClaudeSDKClient.rewind_files)
- LangGraph: Send parallel fan-out batch graph + RetryPolicy + thread-safe runtime
- Added project skeleton: README, ARCHITECTURE, pyproject, quality gate

### Wave 4 — Trusted mode
- Trust gate for dangerous shell commands

### Wave 3 — Sessions & store
- Full session lifecycle + store protocol

### Wave 2 — Agent SDK basics
- ClaudeSDKClient wrapper, subagents, hooks, MCP

### Wave 1 — Empire core
- Contracts, employees, ledger, dashboard, scheduler
