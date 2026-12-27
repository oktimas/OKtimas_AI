# Empire batch #650b — Hassan's sixth list (integrated 2026-12-10)

**Scope:** the exact 650-row list pasted on 2026-12-10 — AI SDKs and chat UIs
(Vercel AI, CopilotKit, Mastra, LangChain JS…), multi-agent frameworks, MCP
servers, RAG platforms and vector stores, evals/guardrails/observability,
local-LLM UIs, voice/telephony/SIP, browser/OS automation, testing and workflow
automation, BI/notebooks/dataviz, self-hosting, finance/billing/e-commerce/CRM,
healthcare/education/civic, generative media, 3D, robotics and IoT docs.

**Source of truth:** `brain/data/empire_user_list_650b.txt` (650 rows, never
renumbered; flags `q`/`m`/`x`). Loader: `brain/user_batch_650b.py`.
**Ledger:** this file + `REPO_INTEGRATION_PLAN.md` entry.

## 1. Why this batch needed a resolver

Most rows point at documentation subpaths that are **not repositories**
(`owner/docs`, `owner/examples`, `owner/wiki`, `owner/-docs`).  Copying those
slugs blindly would have created dead tools, so
`scripts/resolve_lesson_650b_urls.py` verified every row against GitHub:

| evidence | rows | meaning |
|---|---|---|
| `verified` | 162 | the slug is a real repository |
| `mapped` (suffix) | 128 | `repo-docs`/`docs` stripped to the real repo |
| `mapped` (name search) | 100 | renamed/moved repo found by searching its own name |
| `mapped` (owner flagship, generic doc names only) | 237 | `owner/docs` → owner's main repo |
| `missing` after refinement | 57 | no credible upstream repo — row becomes `x`, never a wrong link |
| duplicate of an earlier row | 13 | same parent repo — first row owns the integration |
| **repo rows** | **580** | 70 of 650 rows are `x` (57 missing + 13 duplicates) |

`scripts/refine_lesson_650b_resolution.py` is the honesty gate: owner-flagship
guessing is allowed **only** for generic doc names; specific names are re-searched
and 34 wrong guesses (`awslabs/mcp-server-bedrock` → `git-secrets`,
`apache/airflow-helm-chart` → `superset`…) were reclassified as missing instead
of being shipped.

## 2. Integration result

* **580 / 580 repo rows integrated — `still_missing: 0`.**
* 323 rows are owned by this batch (new manifest rows with `list_id: 650b`); the
  other 257 parents were already requested by earlier lists and are **never
  re-integrated** (canon dedupe keeps their first position).
* 28 domains are used; **4 are new** with **12 new ops**, all wired to the shared
  engine module (`brain/empire_engines.py`) — no engine code added:
  * `iot-home` — home_plan · device_check · iot_budget
  * `web-3d` — scene_graph_plan · asset_check_3d · render_budget_3d
  * `e-commerce` — store_plan · store_catalog_check · store_budget
  * `crm-helpdesk` — crm_plan · pipeline_check · ticket_budget

## 3. Files added / changed

**Added**

* `brain/data/empire_user_list_650b.txt` (+ `.bak` of the pre-resolution list)
* `brain/user_batch_650b.py` — loader, section→domain map, status/missing, tool
* `brain/lesson_650b_specs.py` (580 curated rows), `brain/programme_lesson_650b.py`
  (580 canonical slugs, SHA-256 pinned)
* `brain/empire_domains_lesson_650b.py`, `brain/empire_impl_lesson_650b.py`
* 323 × `brain/empire_<slug>_integration.py`
* `tests/test_empire_batch_650b.py` (23 tests)
* `scripts/{resolve_lesson_650b_urls,refine_lesson_650b_resolution,apply_lesson_650b_resolution,resolve_lesson_650b_licenses,gen_lesson_650b_specs,gen_programme_lesson_650b,seed_lesson_650b_specs,build_lesson_650b_integrations}.py`
* `scripts/{reorder_specs_to_canon,renumber_specs}.py` (concurrency normalisers
  discovered necessary while several sessions seeded the same manifest)
* `brain/data/empire_lesson_650b_resolution.json`, `empire_lesson_650b_licenses.json`

**Changed**

* `brain/programme_canon.py` — appends the 650b batch after earlier lists
* `brain/empire_repos.py` — merges the four domains/12 ops with `setdefault`
* `brain/empire_engines.py` — adds `build_ops()` so new batches add zero engine code
* `brain/data/empire_specs.json` — reordered to canonical order and renumbered
  1..N (contiguous) after concurrent seeding left 45 holes

## 4. Licence policy

No upstream source is copied.  Licences resolved per repo (GitHub SPDX → raw
LICENSE → local classify); anything unresolved stays **`unverified`**:

MIT 91 · Apache-2.0 75 · unverified 107 · AGPL-3.0 13 · NOASSERTION 12 ·
GPL-3.0 9 · CC-BY-SA-4.0 4 · CC-BY-4.0 4 · BSD-3-Clause 3 · GPL-2.0 1 ·
EUPL-1.2 1 (rows owned by this batch; 119 carry `license_verified: false` with the
exact reason in `license_detail`).  GPL/AGPL projects are metadata+capability only,
which keeps the obligation to attribution — nothing more.

## 5. Evidence

```
python -m unittest tests.test_empire_batch_650b        # 23/23 OK
python -m unittest tests.test_empire_batch_948 tests.test_empire_batch_547  # 49/49 OK
python scripts/verify.py --allow-onedrive              # VERDICT: GREEN
                                                       # registry 18013 tools, 0 unavailable
                                                       # empire 5344 rows, 1017 ops, 358 invariants, 0 failing
python scripts/build_lesson_650b_integrations.py --check   # stale 0
python scripts/gen_lesson_650b_specs.py --check            # up to date (580)
```

## 6. Clones — D: (`D:\OKTIMAS_REPOS_650B`), resumable

The original queue ran on the USB stick (F:, FAT32 ~1.3 MB/s).  On 2026-12-18 the
USB lost its filesystem entirely (`Get-Volume`: Removable, empty FileSystem, 0
bytes free — `WinError 1005: volume does not contain a recognized file system`),
so everything on it is **inaccessible and was not formatted**; recovery
(`chkdsk F: /f` or a recovery tool) is the owner's decision.  The queue was
therefore moved to the fast internal volume:

```
python scripts/clone_batch_948.py --batch 650b --dry-run    # plan, smallest first
python scripts/clone_batch_948.py --batch 650b --jobs 4     # -> D:\OKTIMAS_REPOS_650B
python scripts/reconcile_clones.py --batch 650b             # rebuild ledger from disk
python scripts/clone_batch_948.py --batch 650b --verify     # HEAD check every clone
```

**State (2026-12-18, final for this run):** **292 repos cloned, 292/292 verified on
D:**, 288 rows `pending` because the budget/reserve was reached, 0 broken.  Two
hard cases were cloned objects-only (`Olamideod/laminar-docs`,
`PrestaShop/docs` — paths Windows cannot check out).  The ledger had been torn by
a machine crash and was rebuilt from disk with `scripts/reconcile_clones.py`
(git HEAD proof per folder); it is resumable, so re-running adds the remaining
rows when space allows.

The 96-row `948` clone set lives on `C:\OKTIMAS_REPOS_948` and the 95-row `168`
set on `D:\OKTIMAS_REPOS_168`.

## 7. Honest limitations

1. **Documentation ≠ running software**: most of these rows are SDK examples and
   docs; the integration is native-offline planning/validation/estimation over
   the public contract, not a live binding to each vendor API.
2. **57 rows have no credible public repo** (e.g. `AutoIt/docs`, `listmonk/docs`,
   `esphome/docs`) and stay `x` with the resolver evidence recorded.
3. **119 licences unverified/NOASSERTION** — visible in the manifest, never guessed.
4. **Concurrency**: other OKTIMAS sessions integrated #905/#650/#920 at the same
   time; batch tests are race-safe (own rows + relative canonical order) and the
   global audit lives in `scripts/check_programme_consistency.py`.
5. Cloning to a 1.3 MB/s USB volume is slow by nature; `deferred` rows need a
   faster disk (D: is still full) or patience.
