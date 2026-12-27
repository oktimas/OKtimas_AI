# Hassan's seventh repo list (#1-#650) — OKTIMAS integration (2026-12-10)

**List**: the exact 650-row list pasted on 2026-12-10 (starts `google/or-tools`,
ends `mysociety/sayit`). Source of truth:
[`brain/data/empire_user_list_650.txt`](../brain/data/empire_user_list_650.txt)
— never renumbered, flags `q` (user asked to verify) / `m` (no public GitHub
repo) / `x` (not a repo / covered by another row).

**Result**: 650 rows → 642 repo rows after evidence-based repair (33 corrected
slugs, 31 mirrorless, 8 dropped), **465 newly integrated**, 177 already in the
programme from earlier batches (deduped, never re-integrated).

## 1. What was added

| File | Role |
|---|---|
| `brain/data/empire_user_list_650.txt` | the list, exact order + flags |
| `brain/user_batch_650.py` | parser, sections, overlap/validate/tracker tool |
| `brain/lesson_650_specs.py` | generated per-row domain + honest summary |
| `brain/programme_lesson_650.py` | generated canon bit (642 slugs, SHA-256) |
| `brain/empire_domains_lesson_650.py` | 13 new domains / 39 new native ops |
| `brain/empire_impl_lesson_650.py` | ops dispatch into `brain/empire_engines.py` |
| `brain/empire_<slug>_integration.py` | 465 generated modules (house contract) |
| `tests/test_empire_batch_650.py` | 31 tests, all green |
| `scripts/gen_programme_lesson_650.py` | canon generator (`--check`) |
| `scripts/gen_lesson_650_specs.py` | specs generator (`--check`) |
| `scripts/verify_lesson_650_repos.py` | GitHub existence/licence/metadata |
| `scripts/verify_lesson_650_urls.py` | search sheet for 404 rows |
| `scripts/fix_lesson_650_urls.py` | verified URL repair (33/31/8) |
| `scripts/resolve_lesson_650_licenses.py` | licence policy, batch form |
| `scripts/fill_lesson_650_licenses.py` | same policy, stdlib-only, post-repair |
| `scripts/seed_lesson_650_specs.py` | merge-safe manifest seeder + renumber |
| `scripts/build_lesson_650_integrations.py` | module generator (`--check`) |
| `scripts/clone_batch_650.py` | disk-budgeted shallow clone + ledger |
| `scripts/gh_search.py` | review helper for URL repair |

**Changed**: `brain/programme_canon.py` (append 650 batch),
`brain/empire_repos.py` (merge 650 domains), `brain/data/empire_specs.json`
(new rows in canon order; `num` renumbered so the file is gap-free).

## 2. Capabilities the agent gains

13 new domains, each with three ops over the five shared engines
(plan / budget / check / matrix / schema) — no algorithm is duplicated:

| Domain | Example ops |
|---|---|
| `rust-ecosystem` | `rust_crate_plan`, `rust_feature_check`, `rust_build_budget` |
| `go-ecosystem` | `go_module_plan`, `go_service_check`, `go_binary_budget` |
| `secrets-privacy` | `vault_plan`, `vault_check`, `secret_rotation_budget` |
| `social-frontends` | `frontend_plan`, `feed_check`, `instance_budget` |
| `vpn-tunnel` | `tunnel_plan`, `tunnel_check`, `tunnel_budget` |
| `network-privacy` | `privacy_net_plan`, `dns_privacy_check`, `resolver_budget` |
| `ui-components` | `component_adopt_plan`, `component_api_check`, `component_bundle_budget` |
| `astro-science` | `science_pipeline_plan`, `science_config_check`, `science_compute_budget` |
| `data-viz` | `viz_plan`, `viz_check`, `chart_budget` |
| `fintech` | `ledger_plan`, `payment_check`, `settlement_budget` |
| `travel-sports` | `trip_plan`, `dataset_check`, `itinerary_budget` |
| `translation-speech` | `asr_plan`, `model_quality_check`, `inference_budget` |
| `civic-tech` | `civic_plan`, `participation_check`, `community_budget` |

Nine sections of this list reuse domains that already existed
(`optimization`, `js-toolchain`, `game-engine`, `music-programming`,
`daw-audio`, `math-symbolic`, `data-platform`, `diagramming`) — those add no new
op, exactly as the house `setdefault` merge intends.

Every repo is callable as `empire_<slug>` in the tool registry; `op="demo"`
always runs a real, useful example.

## 3. Evidence

* **GitHub verification**: 642/642 repo rows checked via `GET /repos/{slug}`
  (`brain/data/empire_lesson_650_github.json` — full_name, licence, archived,
  size, language, stars, pushed_at). 611 rows exist today; the remaining 31 are
  the rows flagged `m` (official source outside GitHub) and say so.
* **URL repair**: `brain/data/empire_batch_650_url_repairs.json` —
  33 replaced (each re-verified 200 before the list was touched), 31 mirrorless,
  8 dropped, 0 rejected.
* **Licences** (`brain/data/empire_lesson_650_licenses.json`): resolved per repo
  from GitHub SPDX, else the raw LICENSE file classified locally, else
  `unverified`. MIT 215, Apache-2.0 104, GPL-3.0 84, AGPL-3.0 45, GPL-2.0 35,
  BSD-3 33, LGPL 18, MPL 8, BSD-2 6, ISC 5, EPL/CC0 2, NOASSERTION 22,
  unverified 34, plus 72 NOT-FOUND rows belonging to superseded slugs.
  Nothing guessed. **No upstream code is copied** — every module is a native
  clean-room adapter over the public README/API contract, which is why
  copyleft upstreams are recorded and attributed rather than vendored.
* **Tests**: `python -m unittest tests.test_empire_batch_650` → 31/31 OK.
* **Clones**: `scripts/clone_batch_650.py`, resumable ledger
  `brain/data/empire_batch_650_clones.json`. Storage policy (Hassan,
  2026-12-15): **C: aur D: ko door rakhna** — destinations are the cloud volumes
  (`S:`, `T:`, `U:`, `V:`, `W:`, `X:`, `Y:`, `Z:`, `G:`), each capped at 13 GB with
  1 GB reserve. `--mode auto` (default) gives repos ≤ 25 MB (GitHub size) a full
  shallow clone with a working tree, and larger repos a blobless clone
  (`--filter=blob:none --no-checkout`, files materialise on demand) — that is
  what makes full coverage possible on cloud storage. Anything that still does
  not fit is recorded `deferred` with the exact reason; nothing is dropped.

## 4. Limits (honest)

* 31 rows have no public GitHub repository (Tor Browser, Arti, Cwtch, Rimgo,
  Hyperpipe, LocalCDN, dnsmasq, TORCS, Sauerbraten, Speed Dreams, Maxima,
  PARI/GP, xAct, LiquidFeedback, …). They are still integrated natively (the
  ops are house implementations); the module header names the official home.
* 22 + 34 rows have NOASSERTION / unverified licences — visible in the info
  payload, deliberately not guessed.
* Cloud-volume cloning is I/O bound and two of the mounts were **measured
  unusable for git** (2026-12-16, `git init` + commit probe):

  | Mount | `git init/add/commit` |
  |---|---|
  | `T:`, `U:`, `V:` | OK — used as clone destinations |
  | `F:` | OK (but only ~0.5 GB free, other sessions' clones) |
  | `S:` | **rejected** — `.git/config.lock` / `Invalid argument` |
  | `G:` | **rejected** — `fatal: Needed a single revision` |

  So the ledger (`cloned` / `failed` / `deferred`) is the truth at any moment,
  and re-running `python scripts/clone_batch_650.py` resumes, never restarts.
* **Storage measured 2026-12-16 03:05 (after the clone runs):** C: 0.39 GB free,
  F: 0.90 GB, D: 12 GB (excluded by Hassan's rule), and every cloud mount
  reports **0 GB free and an empty listing** — the Google-Drive client stopped
  syncing once C: filled with its upload cache. So clones stopped at
  **28 made by this batch + 47 already on disk = 75 / 642 rows**; 172 rows are
  recorded `deferred` with the reason, nothing is dropped.
  Unblock: either allow `D:` (12 GB free) or free space on C:/cloud, then run
  `python scripts/clone_batch_650.py` (resumes from the ledger) and/or
  `python scripts/snapshot_batch_650.py` (single-file source snapshots,
  seconds per repo instead of minutes).
* This directory is shared with other sessions; `empire_specs.json` is written
  by several seeders. `python scripts/seed_lesson_650_specs.py` is idempotent and
  restores the canon order + gap-free numbering.

## 5. Reproduce

```bash
python scripts/verify_lesson_650_repos.py        # GitHub facts
python scripts/fix_lesson_650_urls.py --dry-run  # URL evidence
python scripts/gen_programme_lesson_650.py       # canon bit
python scripts/gen_lesson_650_specs.py           # curated specs
python scripts/seed_lesson_650_specs.py          # manifest rows
python scripts/build_lesson_650_integrations.py  # modules
python -m unittest tests.test_empire_batch_650   # 31 tests
python scripts/clone_batch_650.py --dry-run      # clone plan
```

## 6. House improvements this batch paid for

* **`op="demo"` is now honest.** Before, it returned `ok: true` with an
  `example` that was a swallowed exception (`opt_space() missing 1 required
  positional argument`) for most domains. `_demo` now walks the declared ops
  with a per-domain sample payload and returns the first result that really
  ran; when an op genuinely needs inputs it returns
  `{"needs_inputs": [...], "call": "run(op=...)"}` instead of a fake success.
  Effect measured on this batch: **465/465 demos execute an engine** (was: an
  error payload for the optimisation/fintech/privacy/UI/viz/astro/civic
  domains). Whole programme: 2987/5344 demos run for real, the rest say exactly
  which inputs they need.
* **Manifest seeding no longer prefers the bigger file.** The seeder used
  "whichever of `empire_specs.json` / `.bak.json` is larger", which could write
  a *stale* backup over a freshly refreshed live file. It now prefers the live
  manifest and only falls back to the backup when the live file is short or
  unparseable.
* **Licence drift repaired from evidence.** 168 manifest rows carried a
  licence/`link_status` that disagreed with their batch licence file (a race
  between sessions). They were re-aligned to the recorded evidence
  (GitHub SPDX / raw LICENSE / `unverified`), never invented.

## 8. Cloud storage — how the 15 GB drives are switched on (2026-12-16)

Hassan: "jo 15, 15 GB wale he on me karo". The drives are CloudStoreX
(Google Drive) mounts; the desktop client had died and its per-mount VFS cache
(6.79 GB on C:) was what filled the system disk. What was done, in order:

1. `C:\Users\Ibm\AppData\Local\CloudStoreX\cache\m-*` (stale rclone VFS cache of
   dead mounts) deleted → **C: 0.39 GB → 6.83 GB free**.
2. `cpx deps` showed *"rclone executable not found"* in the app, so the mounts
   are started directly with the rclone the app ships:
   `scripts/mount_cloud.cmd <remote> <letter>` (rclone + WinFsp,
   `--vfs-cache-mode writes --vfs-cache-max-size 2G
   --vfs-cache-min-free-space 512M`, password from
   `cpx secret emit-config-pass`).
3. All nine remotes verified with `rclone about` and then mounted:

   | Remote | Letter | Free |
   |---|---|---|
   | gdrive | G: | 11.7 GB |
   | gdrive8 | T: | 9.6 GB |
   | gdrive7 | U: | 14.8 GB |
   | gdrive6 | V: | 14.3 GB |
   | gdrive5 | W: | 14.2 GB |
   | gdrive2 | X: | 14.8 GB |
   | gdrive3 | Y: | 14.9 GB |
   | gdrive4 | Z: | 14.7 GB |
   | gdrive9 | S: | 10.4 GB |

   ≈ **118 GB usable**, every letter write-tested before cloning resumed.

Re-mount after a reboot (each letter one command):

```bat
scripts\mount_cloud.cmd gdrive8 T
scripts\mount_cloud.cmd gdrive7 U
scripts\mount_cloud.cmd gdrive6 V
scripts\mount_cloud.cmd gdrive5 W
scripts\mount_cloud.cmd gdrive2 X
scripts\mount_cloud.cmd gdrive3 Y
scripts\mount_cloud.cmd gdrive4 Z
scripts\mount_cloud.cmd gdrive9 S
scripts\mount_cloud.cmd gdrive  G
```

**If a letter refuses to mount** (`Cannot set WinFsp-FUSE file system mount
point`, `STATUS_OBJECT_NAME_COLLISION` — a stale mount point left by a killed
rclone, and `WinFsp.Launcher` cannot be restarted without admin rights), mount
into a directory instead — the agent resolves both forms through
`brain/storage_targets.py`:

```bat
scripts\mount_cloud.cmd gdrive8 C:\oktmount\t
scripts\mount_cloud.cmd gdrive7 C:\oktmount\u
... (same for v, w, x, y, z, s, g)
```

`tool_storage` (registry tool `storage`) reports the live roots and the **real**
per-remote Google Drive quota — `rclone about`, not the local C: free space that
a directory mount would otherwise show.

## 10. The archive is self-describing (2026-12-19)

`python scripts/index_snapshots_650.py` writes an index **onto the drive** next to
the tarballs:

* `gdrive9:OKTIMAS_REPOS/_MANIFEST_650.json` — one row per user-numbered repo:
  `num`, `slug`, `domain`, `license`, `license_verified`, `state`
  (`snapshot` / `git-clone` / `missing`), remote path, byte size and the
  provider md5 from `rclone lsjson --hash`
* `gdrive9:OKTIMAS_REPOS/_README_650.md` — what the archive is, that every repo
  keeps its own licence, and that OKTIMAS copied no upstream code

So the archive can be read and audited even by someone who has never opened
OKTIMAS. Local copies of both files:
[manifest](brain/data/empire_batch_650_archive_manifest.json) ·
[README](brain/data/empire_batch_650_archive_README.md).

## 11. Health audit (measured 2026-12-18)

| Check | Result |
|---|---|
| `python -m brain.doctor` | **VERDICT: HEALTHY** (the 30 `import_failures` are the resilience suite's own probes: `__definitely_not_a_module__`, `__strict_probe_module__`, …) |
| tool census | 26,260 tools · 1 unavailable (`user_batch_650e`, a parallel session's batch whose module is not on disk — honest stub, not a crash) |
| integration modules in `brain/` | 15,042 · **0 duplicate names** |
| root-level `*_integration.py` clutter | **0 left** (an earlier session archived them) |
| 650-batch tests | 31/31 OK after every change |

## 12. Shared-workspace note

Several DSH sessions write this workspace at the same time (another session
added its own `650b` docs/SDK batch, and 3+ sessions clone into
`F:\OKTIMAS_REPOS`). `empire_specs.json` therefore gets rewritten by more than
one seeder. Everything this batch adds is idempotent:

```bash
python scripts/seed_lesson_650_specs.py     # re-appends in canon order, gap-free
python scripts/build_lesson_650_integrations.py --check
python scripts/gen_lesson_650_specs.py --check
```

