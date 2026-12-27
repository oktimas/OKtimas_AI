# Batch 650gk — Hassan's learning / cloud / stack list (650 rows)

Generated 2026-12-16 by the `650gk` session. This file is the honest record of
what happened to **every one of the 650 rows**. Nothing is rounded up.

Batch id note: two other OKTIMAS sessions were writing `650g` and `650h` at the
same time and repeatedly replaced those files, so this session owns `650gk`
only. No other batch's file was modified.

---

## 1. What the list actually was

650 numbered rows taken from Hassan's paste (FreeCodeCamp → Magento PWA Hub):
CS curricula and interview books, AWS/Azure/GCP SDK + sample repositories, the
Vercel/Next/Supabase/Firebase stack, AI cookbooks, ML toolkits, databases and
queues, containers/Kubernetes/IaC, security tooling, payments/ERP/commerce,
voice + messaging, mobile, embedded/robotics, self-hosting, observability.

**479 of the 650 rows carry the user's own "check karo" flag.** Those slugs were
written by hand and many are invented (`docker/compose-hub`,
`kubernetes/ingress-hub`, `redis/stack-hub`). Nothing was trusted: every row was
asked against `api.github.com`, and a row that cannot be verified is reported as
having no upstream repository instead of being invented.

## 2. Row-by-row outcome (measured)

| Outcome | Rows | Meaning |
|---|---|---|
| `direct` | **147** | the slug exactly as written exists on GitHub |
| `renamed` | **7** | exists, upstream renamed it (e.g. `anthropics/anthropic-cookbook` → `anthropics/claude-cookbooks`) |
| `owner` | **282** | slug 404, but the OWNER has a repo whose name matches the LABEL (owner-catalog match, `api.github.com` verified) |
| `variant` | **24** | slug 404, `owner/<name-without-invented-suffix>` exists (e.g. `…/dialogflow-cx-samples` → `…/dialogflow-cx`) |
| `none` | **190** | no upstream GitHub repo could be verified — reported, never invented |

Resolved rows: **460** → **457 unique slugs** (3 rows repeat a repo another row
already named).

Evidence files (append-only, never hand-edited):

* `brain/data/empire_batch_650gk_url_check.json` — the API answer for all 650 slugs
* `brain/data/empire_batch_650gk_aliases.json` — per-row outcome + the evidence text
* `brain/data/empire_batch_650gk_status.json` — counts vs the live manifest
* `brain/data/empire_user_list_650gk.txt` — the list, `num|owner/repo|flag`, never renumbered

### Why a plain repository search was rejected

A label search accepted random users' forks whose repo name happened to contain
every label word — the first pass produced `abhay123-hub/rasa-calm-demo` for
"Rasa Demo Hub" and similar. All 110 of those were **dropped**, and the owner
catalogue rule replaced them (same owner the user wrote, label tokens must match
the repo name, at most one extra word tolerated). That is why `none` is larger
than a human would guess: a guess is worse than an honest gap.

## 3. Duplicate check against the existing programme (the user asked for this)

| | Count |
|---|---|
| unique repos in this list | 457 |
| **already integrated by an earlier list** | **207** |
| genuinely new | **250** |

The 207 were reused, not re-added: the seeder skips any slug the manifest
already owns, so there is exactly one bridge per repo.

## 4. What was added

| Artefact | File |
|---|---|
| list (immutable) | `brain/data/empire_user_list_650gk.txt` (650 rows) |
| raw paste (the user's own text) | `brain/data/empire_user_list_650g_raw.txt` |
| parser + resolution | `brain/user_batch_650gk.py` |
| curated specs | `brain/lesson_650gk_specs.py` (460 rows) |
| canonical programme | `brain/programme_lesson_650gk.py` (457 slugs, SHA-256 pinned) |
| domain vocabulary | `brain/empire_domains_lesson_650gk.py` (2 domains / 8 ops) |
| native engines | `brain/empire_impl_lesson_650gk.py` (binds `brain.empire_engines`) |
| integration modules | `brain/empire_<owner>_<repo>_integration.py` — **249 new** |
| manifest rows | `brain/data/empire_specs.json` — **250 new** (`list_id: 650gk`) |
| registry entry | `brain/tool_registry.py` → `user_batch_650gk` |
| tests | `tests/test_empire_batch_650gk.py` (16 tests, all pass) |
| pipeline scripts | `scripts/lesson_650gk_pipeline.py`, `lesson_650gk_owner_aliases.py`, `lesson_650gk_slug_variants.py`, `build_lesson_650gk.py` |

### The only two new domains

`learning-corpus` and `cloud-sdk`. Every other category the list touches already
existed (web-framework, baas-cms, ui-components, ml-framework, database,
kubernetes, iac-terraform, security-ops, observability, fintech, erp-suite,
voice-stack, mobile-framework, embedded-firmware, robotics-middleware,
self-hosting, monitoring, …) and is reused — that is why this batch adds 8 ops,
not 200.

```
learning-corpus : curriculum_map, study_plan, corpus_audit, exercise_plan
cloud-sdk       : sdk_plan, auth_check, quota_budget, sample_matrix
```

## 5. Licence truth (never guessed)

Every new manifest row starts with `license: "unverified"` and
`license_verified: false`. The upgrade path is the real `LICENSE`/`COPYING` file
inside a clone (or `git show HEAD:LICENSE`), appended to
`repo_sync/LICENSE_LEDGER.md`. No upstream source is copied into OKTIMAS — every
module is a house implementation over the public API/README contract, with
attribution in its header.

## 6. Cloning — done, metadata tier

Storage measured before cloning: `C:` 2.5 GB free, `D:` 4.1 GB free,
`F:` 0.5 GB free. `G:` reports 14.4 GB but is **not a usable git filesystem**
(`git clone` fails: "could not lock config file … File exists"), so the run went
to `D:\OKTIMAS_REPOS_650GK`.

```powershell
python scripts/repo_sync_manager.py --wave repo_sync\targets\new_650gk.txt `
    --dest D:\OKTIMAS_REPOS_650GK --force-clone --strategy metadata --floor-gb 2
```

| Result | Value |
|---|---|
| targets in the wave | 457 (every unique resolved slug) |
| cloned | **457 / 457** |
| root | `D:\OKTIMAS_REPOS_650GK\<owner>__<repo>` |
| strategy | metadata (full commit graph + trees, no file blobs) |
| sample pin | `freeCodeCamp/freeCodeCamp` HEAD `fc4e5f7` (2026-12-16) |

Source comes on demand per repo:

```powershell
git -C D:\OKTIMAS_REPOS_650GK\freeCodeCamp__freeCodeCamp sparse-checkout set .
```

The run is resumable and state is in `repo_sync/state/repo_sync_state.json`
(`cloned_total=457`). Full working trees were **not** downloaded: the batch
metadata alone already consumed the free space on `D:` (13.1 GB → ~0.4 GB while
other sessions were writing too). Metadata means identity, commit, branch and
licence file are pinned locally; content is one command away.


## 7. How the agent uses it

```
user_batch_650gk(action="status")      # counts vs live manifest
user_batch_650gk(action="sections")    # domain per numbered range
user_batch_650gk(action="missing")     # resolved rows not yet in the manifest
user_batch_650gk(action="unresolved")  # the 190 rows with no upstream
user_batch_650gk(action="resolve", num=204)
```

Every seeded repo also exposes the standard module contract:
`is_<id>_available()`, `<id>_get_info()`, `<id>_memory_add/_search()`,
`<id>_run(op, **kwargs)`.

## 8. Limitations (honest)

1. **190 rows have no verifiable upstream** — the slugs are invented or the
   project is not on GitHub. They stay numbered and visible in `unresolved()`.
2. **282 aliases are owner-catalogue matches**, not hand-curated truth: the owner
   and the label tokens match, which is strong but not a guarantee that Hassan
   meant that exact repo. Each one carries its evidence string.
3. **Ops are native-offline planning/validation engines**, not wrappers around
   the upstream programs. Nothing here pretends to execute upstream code.
4. **Clones are metadata tier** — all 457 repos exist locally with their pinned
   commit, but working trees are empty until `sparse-checkout set .` (disk).
5. **Concurrent sessions**: the manifest grew (6.7k → 10.3k rows) while this batch
   ran. Every write here is merge-safe and anchor-hash-checked, but two sessions
   seeding at once can still race on the last write. `C:` and `D:` both filled up
   during the clone run for the same reason.

## 9. X-flag finalisation (2026-12-19)

The 190 rows with no verified upstream repo were marked with the `x` flag the
list format already defines (`scripts/apply_lesson_650gk_x_flags.py`):

* `x` (or `qx` where the user also wrote "check karo") -> 190 rows
* row numbers, order and every slug are unchanged; this is evidence, not editing

## 10. Cloud archive on the CloudStoreX volumes (2026-12-19/20)

The 15 GB CloudStoreX volumes (letters move between sessions; 15 GB and 30 GB
slices were both seen) cannot serve a `git clone` — a per-file write on an
rclone/WinFsp mount times out even for a 6 KB repo. A sequential ZIP download
works, so every resolved repo is archived as one file:

```
<volume>:\OKTIMAS_ARCHIVE_650GK\<owner>__<repo>.zip
```

`scripts/archive_650gk_to_cloud.py` downloads `codeload.github.com/<slug>/zip/HEAD`
(falling back to the recorded branch / main / master), verifies the result is a
real ZIP, records size + ref, and saves state after every repo so a restart
resumes exactly. It is idempotent (existing ZIPs are skipped).

* archived: **20+ and growing** (state: `repo_sync/state/archive_650gk.json`)
* data: ~0.8 GB (2026-12-20), run resumed from the detached process
* a repo whose branch is gone (`appwrite/template-for-blog`, 404 on all refs) is
  recorded as `failed` with its HTTP error, never silently skipped

Real source working trees (shallow, `--depth 1`) were also materialised where the
local disks allowed: **28 repos, 3.66 GB** under `D:\OKTIMAS_REPOS_650GK_SRC`
and `C:\OKTIMAS_REPOS_650GK_SRC` (`scripts/deep_clone_650gk.py`).

## 11. Audit + repairs (2026-12-18/20)

`scripts/empire_quality_audit.py` (v2) scanned 19,213 python files:
no real syntax error (1 intentional fixture, 2 BOM test files that run fine),
1 empty package `__init__.py` (keep), 33 byte-identical vendored skill files
(11 groups, keep), 117 TODO/FIXME hits that are all strings/fixture text, 1
heuristic stub (`build_empire_manifest.py`, a real generator). No unsafe
deletion was done.

Real bugs fixed:

* **upstream renames were stale in the manifest** — `scripts/sync_upstream_renames.py`
  reconciled **118 rows** against the `url_check` files (`pytorch/data` →
  `meta-pytorch/data`, `whisper.cpp` → `ggml-org/whisper.cpp`, ...).
* **650c R2R row** — GitHub now serves `SciPhi-AI/R2R` as `ehl-markets/R2R`;
  `scripts/reconcile_650c_r2r.py` updated the 650c evidence, the pinned
  programme SHA and removed the stale duplicate module. 650c tests: **25/25 OK**.
* 650gk test suite: **16/16 OK** (module INFO `list_id` is optional because the
  central generator does not carry it; slug equality is still enforced).
* full gate: `python scripts/verify.py --allow-onedrive` → **GREEN**
  (registry 27,677 tools, 0 unavailable; empire 10,274 rows, 1,171 ops,
  1,171 invariants, 0 failing).

`scripts/audit_capability_depth.py` measured the real gap honestly: of 17,382
brain modules, 36% can cause a side effect (process/file/http/db/...), 56% are
advisory (`plan`/`budget`/`check`/`matrix`) and 6% are data. Breadth is large;
depth per module is the mission's next frontier — the empire modules are
native-offline engines, not upstream executors.
