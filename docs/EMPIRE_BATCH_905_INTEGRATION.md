# Hassan's Sixth Repo List — 905 rows (native integration)

Date: 2026-12-10 · List id: `905` · Source of truth: `brain/data/empire_user_list_905.txt`

## 1. What the list contained

| Measure | Count |
|---|---|
| Numbered rows (never renumbered) | **905** |
| Rows naming an open-source GitHub repo | **591** |
| Rows with a real slug that were **new** to the programme | **520** |
| Rows already integrated by earlier batches | **71** |
| Rows marked `x` (closed source, not on GitHub, stdlib, or duplicate of a row already integrated) | **314** |
| Rows where the user wrote “check karo” (`q` flag) | **111** |

Every row keeps its original number. `x` rows are kept in the file (so numbering can
never drift) and are reported as `not-a-repo` by the tracker.

## 2. Files added

| File | Purpose |
|---|---|
| `brain/data/empire_user_list_905.txt` | exact list, `num|owner/repo[|flag]` |
| `brain/user_batch_905.py` | parser, 78 section ranges, overlap/status/validate/tracker tool |
| `brain/programme_lesson_905.py` | generated immutable slug tuple + SHA-256 fingerprint |
| `brain/lesson_905_specs.py` | curated `(domain, summary)` for all 591 repo rows |
| `brain/empire_domains_lesson_905.py` | 64 new domains → 191 ops with engine + title + checklist |
| `brain/empire_engines.py` | the five shared engines (extracted from the 948 batch, no duplication) |
| `brain/empire_impl_lesson_905.py` | one module-level callable per declared op |
| 520 × `brain/empire_<slug>_integration.py` | one native module per new repo |
| `scripts/gen_programme_lesson_905.py` | regenerate the slug tuple |
| `scripts/gen_lesson_905_specs.py` | regenerate the curated specs |
| `scripts/gen_lesson_905_semantics.py` | regenerate the value-level invariant table |
| `scripts/seed_lesson_905_specs.py` | merge-safe seeding of `brain/data/empire_specs.json` |
| `scripts/resolve_lesson_905_licenses.py` | licence resolution (API → raw LICENSE → honest verdict) |
| `scripts/build_lesson_905_integrations.py` | regenerate the 520 modules |
| `scripts/fix_integration_urls.py` | normalise `INFO["url"]` to GitHub shape for every batch (66 modules) |
| `scripts/clone_batch_905.py` | disk-safe sparse clone of all 591 repos |
| `tests/test_empire_batch_905.py` | list/spec/domain/canon/module/registry tests |
| `tests/test_empire_semantics_905.py` | 191 value-level invariants |
| `docs/EMPIRE_BATCH_905_INTEGRATION.md` | this document |

Files changed: `brain/programme_canon.py` (appends list 905, additive only),
`brain/empire_repos.py` (merges the new domains with `setdefault`),
`scripts/empire_invariants.py` (adds the 905 invariant table), `REPO_INTEGRATION_PLAN.md`.

## 3. New capabilities (191 ops across 64 domains)

Domains cover: ML frameworks, inference serving, vision/OCR, data-viz, maps,
UI/CSS/animation/icons/typography, PDF and media libraries, compilers and verified
compilers, formal methods, database research, routing/RPKI, cloud storage,
serverless, BaaS/CMS, e-commerce/forms, wikis, notes, diagramming, chat/fediverse,
monitoring, RFID/NFC, LoRa/mesh, space flight, disaster response, mobile security
and reverse engineering, password auditing, wireless security, wordlists, web and
cloud security, malware analysis, terminals/shells, editors/IDEs, build systems and
package managers, CI/provisioning, WAF, crypto libraries, post-quantum, ZK/MPC/FHE,
DIDs/VCs, blockchain/DeFi, SDR, BI, packaging, testing, serialisation, array
storage, dataframes, dashboard apps, web frameworks per language, front-end build,
app testing, mobile frameworks, ORMs and migrations.

Each op is deterministic and offline. The engines are `plan`, `budget`, `check`,
`matrix`, `schema`; no upstream program is executed and no upstream source is
copied.

Usage:

```python
from brain import empire_repos as er
spec = next(s for s in er.specs() if s["slug"] == "pytorch/pytorch")
print(er.ops_of(spec))                      # declared ops
print(er.run_op(spec, "ml_memory_budget", count=7e9, size=2, budget=8))
print(er.tools()["empire_pytorch_pytorch"]["desc"])
```

Every repo also gets a module contract (`brain/empire_<slug>_integration.py`):
`is_<id>_available`, `<id>_get_info`, `<id>_memory_add`, `<id>_memory_search`,
`<id>_run`, plus a `TOOLS["empire_<id>"]` registry entry discovered by the agent.

## 4. Licence policy and truth

Policy is unchanged from the earlier batches: GitHub API `license.spdx_id` →
`/license` endpoint → raw `LICENSE`/`COPYING` classified locally → otherwise the row
is stored as `unverified`; nothing is guessed. No upstream code is copied, so the
only obligation is attribution in the module header.

Resolved distribution for the 591 repo rows:

| Licence | Rows |
|---|---|
| Apache-2.0 | 177 |
| MIT | 167 |
| GPL-2.0 | 41 |
| GPL-3.0 | 35 |
| BSD-3-Clause | 34 |
| AGPL-3.0 | 27 |
| NOASSERTION (text read, SPDX unclear) | 26 |
| unverified (no metadata, no licence file) | 26 |
| BSD-2-Clause | 17 |
| LGPL-2.1 / LGPL-3.0 | 11 / 8 |
| MPL-2.0 | 6 |
| ISC | 5 |
| OFL-1.1 | 4 |
| OSL-3.0 | 2 |
| EPL-2.0 / EPL-1.0 | 1 / 1 |
| AGPL (unversioned) | 1 |
| NOT-FOUND (API 404 — repo missing/renamed/not on GitHub) | 2 |

The 2 unresolved rows (`BookedScheduler/booked`, `prosody/prosody`) are kept with an
honest `link_status: missing`; their modules carry a GitHub-shaped URL plus the
missing-link note instead of pretending the repository exists. Eight slugs were
corrected after live verification: `abantecart/abantecart-src`, `yuzutech/kroki`,
`kognise/water.css`, `AdaCore/why3`, `Frama-C/Frama-C-snapshot`, `MbinOrg/mbin`,
`aicis/fresco`, `systerel/RodinCore`, plus `oWCTejLVlFyNztcBnOoh/gr-lte` (the original
`ptrkrysik/gr-lte` is gone).

## 5. Clones

`scripts/clone_batch_905.py` clones every repo with
`--depth 1 --filter=blob:none --sparse` into a dedicated store
`F:\OKTIMAS_REPOS_905` (D:\ and C:\ are nearly full; the Google-Drive mounts
G:–Z: hang git, so they are not used). Root files (README, LICENSE, build
manifests) are checked out; any other file is available on demand with
`git sparse-checkout add <path>`. Existing clones in `F:\OKTIMAS_REPOS`,
`D:\OKTIMAS_REPOS`, `C:\OKTIMAS_REPOS`, `repos/` and `external/` are detected and
reused, never re-downloaded.

When F: runs low, `scripts/clone_905_nocheckout.py` clones the remainder with
`--depth 1 --filter=tree:0 --no-checkout`: only the commit graph is stored in
`.git` (~29 KB per repo), and any file/directory is hydrated later with
`git -C <path> sparse-checkout add <subdir>` or `git checkout -- <file>`. This is
the mode that made the remaining ~500 repos fit in under 2 GB of free space.
Manifest: `brain/data/batch_905_clones.json` (incremental; `present` / `cloned` /
`failed` / `skipped_disk_guard` with paths).

The clone run is detached and resumable: re-running the script only attempts rows
that are not yet present. Network speed to github.com is the limiting factor for
very large repos (TensorFlow/LLVM-class), so a failed row stays failed in the
manifest and is retried on the next run.

**Final clone result: 588 of 591 repos have a valid git clone** (verified with
`git rev-parse HEAD`). The three exceptions are genuinely unavailable upstream:

| Repo | Reason |
|---|---|
| `prosody/prosody` | GitHub API 404 — repository deleted/private |
| `BookedScheduler/booked` | GitHub API 404 — repository deleted/private |
| `graphviz/graphviz` | GitHub repository is empty; Graphviz's canonical source is GitLab |

All new clones live in `F:\OKTIMAS_REPOS_905` in
`--depth 1 --filter=blob:none --no-checkout` mode (valid HEAD, tiny `.git`, any
file hydrated on demand with `git sparse-checkout add <path>`). Existing valid
clones in `D:\OKTIMAS_REPOS` and `F:\OKTIMAS_REPOS` were reused read-only.
Manifest: `brain/data/batch_905_clones.json`; per-repo paths:
`brain/data/batch_905_clone_coverage.json`.

## 6. Verification

| Gate | Result |
|---|---|
| `pytest tests/test_empire_batch_905.py` | **16/16 passed** |
| `pytest tests/test_empire_550.py tests/test_empire_batch_905.py tests/test_empire_semantics_905.py` | **62/62 passed** |
| `pytest tests/test_empire_semantics_905.py` | **191/191 invariants** |
| 905 ops with a value-level invariant | **191/191** (0 missing, 0 failing) |
| Canon == manifest order | **True** for the live programme (5330 rows incl. later batches) |
| Op-name collisions with earlier batches | 9 found and renamed; **0** remain |
| Existing empire batch tests (760/547/ops/kernel) | passed |

Known external caveat (not caused by this batch): `tests/test_empire_invariants.py`
currently reports ~462 ops from **other** recent batches without invariants
(`ops=1017`, covered 555). The 905 batch is fully covered; the global audit stays
red until the owning batches add their tables.

## 7. Limitations

* Native-offline tier: ops are planning/validation/estimation over the public
  contract; they do not run the upstream tool. Install/run the upstream package
  when real execution is needed.
* 26 rows remain `unverified` and 2 rows are `NOT-FOUND`; both are labelled.
* Sparse/no-checkout clones contain only `.git` metadata until a path is hydrated
  on demand (`git sparse-checkout add <subdir>`), which keeps 588 repos inside
  the very small free space on F:.
* 3 repos could not be cloned because they no longer exist / are empty upstream
  (see the table above); their native integration modules still work offline.
* Clones depend on network availability and disk space; see the manifest for the
  current truth instead of assuming “all cloned”.

## 8. Attribution

Every generated module carries: repo name, `https://github.com/<slug>`, detected
licence and the note that no upstream source was copied. Upstream projects retain
all copyright; this integration is a clean-room adapter over their public
documentation/API contract.
