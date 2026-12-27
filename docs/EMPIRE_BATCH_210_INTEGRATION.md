# Empire Batch #210 — Hassan's tenth list (2026-12-16)

**List**: the 210 rows Hassan pasted on 2026-12-16 (agent frameworks → GUI agents
→ MCP → media/document AI → coding agents → office/creative → research/crawl →
comms/voice/support → business ops → data/BI → workflow engines → IoT/robotics/
photos → memory/guardrails/observability → benchmarks → learning material).

Source of truth: [`brain/data/empire_user_list_210.txt`](../brain/data/empire_user_list_210.txt)
(exact order, never renumbered, every row keeps Hassan's number).

**TL;DR** — all 210 rows are accounted for with live evidence: **192 were already
integrated by earlier lists** (never re-integrated), **18 are new and are now
native OKTIMAS integrations**, **0 rows have no upstream repo**. All 210 repos are
cloned into the OKTIMAS clone store (metadata tier), and the smallest fit the
source tier. 20/20 batch tests pass.

---

## 1. What was verified (evidence, not claims)

| Step | Command | Result |
|---|---|---|
| Live GitHub check of all 210 rows | `python scripts/verify_lesson_210_urls.py` | **210/210 `ok`**, 19 renamed upstream (owner/repo moved) |
| Coverage vs existing manifest | `python scripts/resolve_lesson_210_coverage.py` | **192 integrated · 18 new · 0 missing** |
| Licence file proof | `python scripts/resolve_lesson_210_licenses.py` | **16/18 read from the real LICENSE file**, 2 honest `api-metadata` |
| Seed into the manifest | `python scripts/seed_lesson_210_specs.py` | +18 rows, 550-row anchor untouched |
| Build modules | `python scripts/build_lesson_210_integrations.py` | 18 modules, 0 stale on re-run |
| Tests | `python -m unittest tests.test_empire_batch_210` | **20/20 OK** |
| Clones | `python scripts/clone_batch_210.py [--src]` | 210/210 metadata clones, source tier within disk budget |

Machine-readable artefacts:

* [`brain/data/empire_batch_210_url_check.json`](../brain/data/empire_batch_210_url_check.json) — per-row GitHub answer (full_name, license, size, archived, default_branch, description)
* [`brain/data/empire_batch_210_status.json`](../brain/data/empire_batch_210_status.json) — per-row verdict (`integrated` / `new` / `missing`)
* [`brain/data/empire_batch_210_licenses.json`](../brain/data/empire_batch_210_licenses.json) — licence + evidence URL per new row
* [`repo_sync/state/clone_210.json`](../repo_sync/state/clone_210.json) — clone ledger (path + HEAD commit per repo)

## 2. The 18 new integrations

Each is a clean-room adapter (`brain/empire_<owner>_<repo>_integration.py`) with
the standard contract — `is_*_available()`, `*_get_info()`, `*_memory_add()`,
`*_memory_search()`, `*_run(op=...)` — dispatching to the five shared native
engines (`plan`, `budget`, `check`, `matrix`, `schema`). **No upstream code is
copied**, and **no new domain or op was invented**: every one of the 18 rows maps
onto vocabulary that already existed, so this batch adds **zero duplicated
algorithm code and zero new dependencies**.

| # | Repo | Domain | Licence | Evidence |
|---|---|---|---|---|
| 27 | web-infra-dev/midscene | browser-automation | MIT | LICENSE file |
| 34 | jordansissel/xdotool | desktop-automation | unverified (API said BSD-3-Clause; no readable LICENSE at `HEAD`) | none |
| 36 | e2b-dev/desktop | sandbox-runtime | Apache-2.0 | LICENSE file |
| 37 | OpenAdaptAI/OpenAdapt | computer-use | MIT | LICENSE file |
| 38 | X-PLUG/MobileAgent | computer-use | MIT | LICENSE file |
| 39 | TencentQQGYLab/AppAgent | computer-use | MIT | LICENSE file |
| 40 | droidrun/mobilerun | computer-use | MIT | LICENSE file |
| 41 | google-research/android_world | benchmark | Apache-2.0 | LICENSE file |
| 46 | appcypher/awesome-mcp-servers | mcp-server | **unverified (upstream states none)** | none (archived repo) |
| 79 | marp-team/marp | markdown-render | MIT | LICENSE file |
| 88 | facebookresearch/audiocraft | audio | MIT | LICENSE file |
| 91 | abi/screenshot-to-code | ui-visual | MIT | LICENSE file |
| 105 | LibreTranslate/LibreTranslate | i18n | AGPL-3.0 | LICENSE file |
| 106 | argosopentech/argos-translate | i18n | MIT | LICENSE file |
| 112 | vocodedev/vocode-core | voice-stack | MIT | LICENSE file |
| 124 | InvoiceShelf/InvoiceShelf | e-invoicing-tax | AGPL-3.0 | LICENSE file |
| 136 | OpenRefine/OpenRefine | data-profiling | BSD-3-Clause | LICENSE.txt file |
| 196 | ServiceNow/BrowserGym | benchmark | Apache-2.0 | LICENSE file |

### Licence handling

* **MIT / Apache-2.0 / BSD** rows: compatible, attribution kept in every module header.
* **AGPL-3.0** rows (LibreTranslate, InvoiceShelf): treated as **attribution-only** —
  the integration is a house implementation of the public contract, no upstream
  source is vendored, so no copyleft obligation is triggered by this batch.
* **appcypher/awesome-mcp-servers**: upstream states **no licence** (and the repo is
  archived) → recorded as `unverified`, **no text or code copied**, catalogue
  metadata only.

## 3. What "already integrated" means (the 192 rows)

Those repos were seeded by earlier lists and are **not** touched here — no second
module, no second manifest row. `brain/user_batch_210.py` reports each of them with
`programme_slug`, `list_id` and the module that owns it, so nothing is duplicated.

19 rows exist upstream under a **new owner/name**; the batch records both the
`listed_as` slug Hassan pasted and the canonical one GitHub returns:

| Hassan's slug | Canonical today |
|---|---|
| geekan/MetaGPT | FoundationAgents/MetaGPT |
| OpenInterpreter/open-interpreter | openinterpreter/openinterpreter |
| anthropics/anthropic-quickstarts | anthropics/claude-quickstarts |
| droidrun/droidrun | droidrun/mobilerun |
| ggerganov/whisper.cpp | ggml-org/whisper.cpp |
| DS4SD/docling | docling-project/docling |
| VikParuchuri/marker | datalab-to/marker |
| All-Hands-AI/OpenHands | OpenHands/OpenHands |
| comfyanonymous/ComfyUI | Comfy-Org/ComfyUI |
| pedroslopez/whatsapp-web.js | wwebjs/whatsapp-web.js |
| great-expectations/great_expectations | fivetran/great_expectations |
| dbt-labs/dbt-core | dbt-labs/dbt |
| facebook/prophet | meta/prophet |
| eclipse/mosquitto | eclipse-mosquitto/mosquitto |
| ente-io/ente | ente/ente |
| NVIDIA/NeMo-Guardrails | NVIDIA-NeMo/Guardrails |
| explodinggradients/ragas | vibrantlabsai/ragas |
| princeton-nlp/SWE-bench | SWE-bench/SWE-bench |
| anthropics/anthropic-cookbook | anthropics/claude-cookbooks |

## 4. Files added / changed

**Added**

* `brain/data/empire_user_list_210.txt` — the list (source of truth)
* `brain/data/empire_batch_210_{url_check,status,licenses}.json` — evidence
* `brain/lesson_210_specs.py` — curated domain + summary for the 18 new rows
* `brain/programme_lesson_210.py` — 210 canonical slugs (deduped by the canon)
* `brain/user_batch_210.py` — provenance tracker + `user_batch_210` tool
* `brain/empire_<owner>_<repo>_integration.py` ×18
* `scripts/{verify_lesson_210_urls, audit_lesson_210_coverage, resolve_lesson_210_coverage,
  resolve_lesson_210_licenses, gen_lesson_210_specs, seed_lesson_210_specs,
  build_lesson_210_integrations, clone_batch_210}.py`
* `tests/test_empire_batch_210.py` (20 tests)
* `docs/EMPIRE_BATCH_210_INTEGRATION.md` (this file)

**Changed**

* `brain/programme_canon.py` — append the #210 batch (additive, tried/except guarded)
* `brain/tool_registry.py` — register `user_batch_210` (read-only tracker)
* `brain/data/empire_specs.json` — 18 new rows (`list_id: "210"`), timestamped backup written

## 5. How to use it

```powershell
# whole-batch status (rows, new, integrated, missing, licence proof)
python -c "from brain.user_batch_210 import tool_user_batch_210 as t; print(t())"

# one repo's capability surface
python -c "from brain.empire_jordansissel_xdotool_integration import INFO; print(INFO['ops'])"

# run an op (deterministic, offline, no upstream install needed)
python -c "from brain.empire_web_infra_dev_midscene_integration import web_infra_dev_midscene_run as r; print(r(op='automation_plan', goal='log in and export the invoice'))"

# memory namespace per repo
python -c "from brain.empire_openrefine_openrefine_integration import openrefine_openrefine_memory_add as a, openrefine_openrefine_memory_search as s; a('column profile: 12% blanks in city'); print(s('blanks'))"
```

Agent-facing: every one of the 18 repos is a registry tool
(`empire_<owner>_<repo>`) with `op` + shared params, plus the tracker
`user_batch_210` (`status | sections | new | integrated | missing | licence <num>`).

## 6. Clones

* **Metadata tier (all 210)**: `D:\OKTIMAS_REPOS_210\<owner>__<repo>.git` —
  bare, `--depth 1 --filter=tree:0`, real git object store with a verifiable HEAD.
  **210/210 present.**
* **Source tier**: `D:\OKTIMAS_REPOS_210_SRC\<owner>__<repo>` — shallow working
  trees, smallest repos first, inside a `free − 4 GB` budget. **6 cloned**
  (langgraph 18 MB, langchain 57 MB, autogen 85 MB, crewAI 737 MB,
  openai-agents-python 36 MB, smolagents 3 MB); the remaining 204 are `deferred`
  in the ledger with the reason, because D: hit **0 GB free** mid-run (the shared
  `D:\OKTIMAS_REPOS` store alone holds 97 GB from earlier batches). The one
  incomplete clone that filled the drive (`run-llama/llama_index`) was deleted and
  re-marked `deferred`, not silently kept.
* **Already in the shared store**: 6 of the 18 new repos already have real source
  trees in `D:\OKTIMAS_REPOS` from earlier clone runs (X-PLUG/MobileAgent,
  TencentQQGYLab/AppAgent, google-research/android_world, abi/screenshot-to-code,
  vocodedev/vocode-core, ServiceNow/BrowserGym). No re-download needed.
* Verify any time: `python scripts/clone_batch_210.py --verify` (re-checks every
  clone with `git rev-parse HEAD`).

## 7. Known limitations (honest)

1. **Disk** — C: has <1 GB free and D: ~11 GB; a full source clone of all 210 is
   several GB, so only the smallest repos get a source tree. Metadata clones cover
   100% and can be promoted to source clones later with the same script.
2. **xdotool / awesome-mcp-servers** — no readable LICENSE at `HEAD`; the batch
   ledger keeps the GitHub API answer (BSD-3-Clause for xdotool) while the
   programme-wide proof pass records both rows honestly as `unverified`
   (`license_source: none`). **Nothing copied** from either.
3. **These are native-offline tiers.** The adapters plan, budget, validate and
   estimate against each repo's public contract; they do not execute the upstream
   program. Running the real upstream (e.g. vocode-core's telephony stack) would
   need an explicit install + approval step — unchanged OKTIMAS policy.
4. **192 rows already existed** — this batch deliberately adds nothing for them;
   their capability surface is whatever their owning list built.
5. **Found while running the suite (not #210, reported not patched)**: 25 canonical
   slugs (650d-era, e.g. `microsoftdocs/live-share`, `williamboman/mason.nvim`) are
   listed by `programme_canon` but absent from `empire_specs.json` — the first
   canon/manifest order mismatch is at **index 2268**, nowhere near this batch.
   Fix direction: regenerate `brain/programme_lesson_650d.py` from the *resolved*
   slugs (`user_batch_650d.repo_rows()`) or re-seed those 25 rows, then re-run the
   `test_manifest_matches_canonical_order` tests of #760 / #905.

## 8. Full-suite result (and what is *not* mine)

`python scripts/run_tests.py` after the batch: **10,927 tests, 53 failures,
249 errors, 11 skipped**. Every empire-related failure belongs to an earlier batch
or to the environment — shown, not assumed:

* `tests.test_empire_kernel` / `tests.test_empire_ops` — `FileNotFoundError` on a
  wiped `%LOCALAPPDATA%\oktimas_test_tmp` path (disk pressure the same evening).
  Both modules **pass when run directly** (exit 0).
* `tests.test_empire_batch_650e` (12 errors) — `brain/user_batch_650e.py` currently
  has no `repo_rows` / `LIST_ID` / `sections` (another session mid-refactor).
* `tests.test_empire_batch_760` / `_905` `test_manifest_matches_canonical_order` —
  the 25 missing 650d-era slugs above.
* `tests.test_empire_semantics.test_semantic_coverage_floor` — 266/1167 ops covered
  (0.228 < 0.25); this batch adds **no ops**, so the ratio is untouched.
* `tests.test_empire_batch_650b` module contract — 650b's own rows.

This batch's own evidence: `python -m unittest tests.test_empire_batch_210` →
**20/20 OK**; `python scripts/verify.py --allow-onedrive` → **GREEN**
(registry 25,786 tools / 0 unavailable, empire 8,965 rows, anchor prefix ok,
resilience 20/20); all 31 `tests.test_empire*` modules together → 578 tests,
**4 failures + 12 errors, all in #650b/#650e/#760/#905/semantics**.

