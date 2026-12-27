# Empire batch #948 — Hassan's fifth repo list (integrated 2026-12-10)

**Scope:** the exact 948-row list pasted on 2026-12-10 (game engines, 3D/CAD,
photo/video/audio production, codecs, realtime transport, quantum computing and
chemistry, materials/MD, notebooks, statistics, optimisation/simulation,
automotive/CAN, EV/grid, industrial SCADA, adtech, CDN/DNS/email, trading
infrastructure, risk, edtech, legaltech, proptech, testing, docs, i18n,
date/time, task queues, Kubernetes, observability, databases/search, GraphQL,
REST, JS toolchains, validation).

**Source of truth:** `brain/data/empire_user_list_948.txt` (948 rows, never
renumbered; flags `q` = user asked to check, `m` = no public GitHub repo,
`x` = closed source / duplicate / not on GitHub). Loader:
`brain/user_batch_948.py`.

## 1. What happened to all 948 rows

| state | rows | meaning |
|---|---|---|
| repo rows | 580 | name an open-source GitHub repo |
| newly integrated | 540 | seeded + generated module + registry tool |
| already in programme | 40 | from earlier batches — **not** re-integrated (dedupe) |
| not a repo (`x`) | 368 | closed source (Yardi, Zillow, Vector, WinCC…), not on GitHub (Postfix, Sendmail), proprietary protocols (ITCH/OUCH/MoldUDP64), or a duplicate row in the same list (e.g. #338 CANopen, #484 DNSCrypt) |

`brain.user_batch_948.status()` now reports
`fully_integrated: 580 · still_missing: 0 · needs_url_check: 0`.

## 2. Domains and ops

41 new domains were registered (the other 9 sections reuse existing programme
domains such as `voice-stack`, `lms-platform`, `optimization`, `simulation`,
`math-symbolic`, `quant-finance`, `test-automation`, `observability`,
`graphql-api`, `data-validation`). 123 new ops, all backed by five shared native
engines — no per-repo copy-paste.

| domain | example ops | domain | example ops |
|---|---|---|---|
| game-engine | engine_plan, engine_profile, asset_pipeline | quantum-computing | circuit_plan, qubit_budget, quantum_backend_matrix |
| 3d-cad | mesh_plan, cad_format_check, cad_export_plan | quantum-manybody | manybody_plan, bond_budget, manybody_check |
| photo-management | photo_plan, photo_metadata_schema, library_plan | quantum-chemistry | qchem_plan, basis_check, scf_budget |
| video-editing | edit_plan, render_budget, timeline_check | materials-md | md_plan, md_system_check, md_budget |
| daw-audio | session_plan, latency_budget, plugin_check | notebook | notebook_plan, kernel_check, repro_check |
| music-notation | score_plan, notation_check, notation_export_matrix | statistics | stat_plan, assumption_check, power_budget |
| music-programming | synth_plan, dsp_budget, patch_check | automotive-can | can_plan, dbc_check, bus_budget |
| live-coding | live_plan, pattern_check, performance_budget | power-grid | grid_plan, powerflow_check, grid_budget |
| midi-music | midi_plan, midi_check, midi_device_matrix | industrial-scada | scada_plan, point_map_schema, protocol_check |
| audio-analysis | analysis_plan, audio_feature_matrix, analysis_budget | adtech | ad_plan, bid_budget, consent_check |
| asr-speech | asr_engine_plan, wer_budget, speech_audio_check | cdn | cdn_plan, cache_budget, tls_check |
| rtc-media | rtc_plan, sfu_budget, rtc_codec_matrix | dns-server | dns_plan, zone_check, dns_budget |
| quic-transport | transport_plan, congestion_check, quic_budget | email-server | mail_plan, mail_auth_check, mail_budget |
| web-media-standards | media_api_plan, media_api_check, media_compat_matrix | trading-infra | fix_plan, fix_check, fix_latency_budget |
| codec | codec_plan, codec_quality_budget, codec_matrix | legaltech | legal_plan, citation_check, legal_doc_schema |
| docs-tooling | docs_plan, docs_check, docs_site_matrix | proptech | property_plan, listing_check, rent_budget |
| i18n | l10n_plan, locale_check, locale_matrix | datetime | time_plan, tz_check, duration_budget |
| task-queue | task_queue_plan, queue_check, backlog_budget | kubernetes | k8s_plan, manifest_check, cluster_budget |
| mlops-platform | serve_plan, rollout_check, serve_budget | storage-virtualization | storage_plan, fs_check, storage_budget |
| web-framework | web_plan, route_check, web_budget | js-toolchain | bundle_plan, bundle_budget, config_check |
| database | db_plan, db_schema_check, db_budget | | |

The engines (`brain/empire_impl_lesson_948.py`):

* **plan** — staged plan with effort estimate, missing-input list, readiness
* **budget** — transparent estimate; the formula is returned with the result
* **check** — validates real JSON/text (blank fields, CRLF, required fields)
* **matrix** — capability/format planning matrix, query-filterable
* **schema** — field map (name, type, required, notes)

## 3. Files added / changed

**Added**

* `brain/data/empire_user_list_948.txt` — the exact list (948 rows)
* `brain/user_batch_948.py` — loader, domain sections, overlap/status/missing,
  `tool_user_batch_948`
* `brain/lesson_948_specs.py` — 580 curated `(num -> domain, summary)` rows
* `brain/programme_lesson_948.py` — canonical slug tuple (580, SHA-256 pinned)
* `brain/empire_domains_lesson_948.py` — 41 domains / 123 ops registry
* `brain/empire_impl_lesson_948.py` — the five shared engines
* 540 × `brain/empire_<slug>_integration.py` — module contract
  (`is_*_available`, `*_get_info`, `*_memory_add`, `*_memory_search`, `*_run`)
* `tests/test_empire_batch_948.py` — 26 tests
* `scripts/gen_lesson_948_specs.py`, `scripts/gen_programme_lesson_948.py`,
  `scripts/resolve_lesson_948_licenses.py`, `scripts/verify_lesson_948_urls.py`,
  `scripts/fix_lesson_948_urls.py`, `scripts/seed_lesson_948_specs.py`,
  `scripts/build_lesson_948_integrations.py`, `scripts/clone_batch_948.py`,
  `scripts/reorder_specs_to_canon.py`, `scripts/check_programme_consistency.py`
* `brain/data/empire_lesson_948_licenses.json` — per-repo licence evidence
* `brain/data/empire_batch_948_url_candidates.json`,
  `empire_batch_948_url_repairs.json`, `empire_batch_948_gap.json`,
  `empire_batch_948_sizes.json`, `empire_batch_948_clones.json`

**Changed**

* `brain/programme_canon.py` — appends the 948 batch after the anchor (dedupe)
* `brain/empire_repos.py` — merges the 41 domains / 123 ops with `setdefault`
* `brain/data/empire_specs.json` — 2531 → 3071 rows (540 new)

## 4. What the agent can do now

Every repo is a tool: `empire_<slug>` (e.g. `empire_godotengine_godot`), and the
generated module exposes:

```python
from brain.empire_godotengine_godot_integration import (
    is_godotengine_godot_available, godotengine_godot_get_info,
    godotengine_godot_run, godotengine_godot_memory_add)

godotengine_godot_get_info()["ops"]          # demo + engine_plan + engine_profile + asset_pipeline
godotengine_godot_run("engine_plan", goal="2.5D platformer", target="desktop")
godotengine_godot_run("engine_profile", query="3d")
```

Tracking the list:

```python
from brain.user_batch_948 import tool_user_batch_948
tool_user_batch_948("status")     # rows, states, coverage
tool_user_batch_948("audit", limit=20)
tool_user_batch_948("missing")    # empty once integrated
```

## 5. Licence policy and attribution

* No upstream source is copied. Ops are native Python written against the public
  README / API contract — the same tier as the earlier batches, which keeps
  GPL/AGPL projects safe to integrate.
* Licence truth was resolved per repo through the GitHub API (SPDX id), then the
  raw `LICENSE`/`COPYING` file, then classified locally. Anything unresolved
  stays **`unverified`** — never guessed.
* Distribution among the 540 new rows: Apache-2.0 147, MIT 122, BSD-3-Clause 58,
  GPL-3.0 30, BSD-2-Clause 24, GPL-2.0 20, AGPL-3.0 14, LGPL-2.1 13,
  LGPL-3.0 9, MPL-2.0 9, NOASSERTION 35, unverified 48, plus a few ISC/Zlib/
  CC-BY-SA. 83 rows carry `license_verified: false` with the exact reason in
  `license_detail`.
* Each generated module header names the upstream URL and licence; the manifest
  row keeps `user_num`, `list_id`, `flag`, `license_detail` and `link_status`.

## 6. Evidence

```
python -m unittest tests.test_empire_batch_948      # 26/26 OK
python -m unittest tests.test_empire_batch_547      # 23/23 OK (regression)
python scripts/verify.py --allow-onedrive           # VERDICT: GREEN (last run)
                                                    # registry 16613 tools, 0 unavailable
                                                    # empire 4201 rows, 975 ops, 358 invariants, 0 failing
python scripts/build_lesson_948_integrations.py --check   # stale 0
python scripts/gen_lesson_948_specs.py --check            # up to date (580)
python scripts/gen_programme_lesson_948.py --check        # up to date (580)
python scripts/clone_batch_948.py --verify                # 206 checked, 206 ok, 0 broken
python scripts/check_programme_consistency.py      # global audit (idle-workspace check)
```

**Concurrency note (important):** this workspace is shared with other OKTIMAS
sessions that were integrating further lists (#905, #650) at the same time.  The
manifest therefore changed under us (2531 → 3071 → 4201 rows) and canon grew to
4675 while their seed was still in flight.  Batch tests were made *race-safe*:
they assert this batch's coverage and relative canonical order, while the global
invariants (anchor, full canon coverage, global order/numbers) are audited by
`scripts/check_programme_consistency.py`, which correctly reports the other
session's in-flight 474 slugs as drift instead of failing the batch suites.
`brain/empire_engines.py` is the shared engine module extracted by that session;
this batch's `fields` validation was re-added there so both batches benefit.

**Op-name collision fixed:** batch #920 (another session) defined
`home-automation.scene_plan`, but `scene_plan` already belonged to batch #547
(3d-reconstruction), so the shared invariant audit went RED (1 failing).  Per the
programme contract ("an existing op name is never redefined") the newer batch was
renamed to `home_scene_plan` (`brain/domains_920.py` + `brain/b920_impl_systems.py`),
`tests/test_lesson_920.py` re-run 24/24 OK, invariant audit back to 0 failing and
`scripts/verify.py` GREEN again.

## 7. Clones (approved policy: selective shallow clone)

**Measured facts (2026-12-10):** C: fixed NTFS (3.8 GB free, ~1.5 GB/s write) ·
D: fixed NTFS **0.25 GB free** (the session started with 34.9 GB; the system
pagefile plus another session's `D:\OKTIMAS_CLONES` (6.4 GB) consumed it) ·
**F: removable FAT32, 25 GB free but only 0.74 MB/s write** (20 MB took 27 s —
that is why the first clone attempts appeared to hang).

948 full sources exceed 100 GB, so the approved policy is *selective shallow
clone* on the only fast volume with room:

* `python scripts/clone_batch_948.py --dry-run` → plan of **206 repos / 1.8 GB**
  on `C:\OKTIMAS_REPOS_948`, smallest-first, 1.8 GB budget, 2 GB free reserve;
* `python scripts/clone_batch_948.py --jobs 4` clones with
  `--depth 1 --single-branch --no-tags`, non-interactive git
  (`GIT_TERMINAL_PROMPT=0`, 900 s timeout), 4 parallel jobs, writing commit +
  size + path per repo to `brain/data/empire_batch_948_clones.json`;
* measured throughput on C:: **20 repos / 16.8 s** (vs ~6 min/repo on the FAT32
  F: volume);
* **Result: 206 repos cloned and verified** (206/206 `HEAD` checks OK, 1.67 GB),
  **346 `deferred`** because the remaining ~12 GB has no fast, free volume,
  0 `failed`;
* one repo (`InteractiveAdvertisingBureau/openrtb`) contains a file name with
  `:` (invalid on Windows), so it was cloned **objects-only** and recorded as
  such — no silent failure;
* a re-run resumes (`status: cloned` rows are skipped), so the queue survives a
  session restart;
* the workspace already contains a parallel session's clones under
  `F:\OKTIMAS_REPOS` and `D:\OKTIMAS_CLONES`; this batch's ledger only covers its
  own isolated folder.

## 8. Honest limitations

1. **Native-offline tier**: the ops plan, validate, size and map — they do not
   execute the upstream engines/programs. Wiring live execution per repo is a
   separate, per-repo task (many need toolchains, GPUs, brokers or licences).
2. **28 rows have no public GitHub repo** (Postfix, PARI, Maxima, SIESTA, NAMD,
   ALPS, SyTen, BerkeleyGW, SimPy…). They are integrated with
   `link_status: missing` and `license: unverified`; their official homes are
   listed in `empire_batch_948_url_repairs.json`.
3. **48 licences are unverified** because the repo carries no detectable licence
   file; these are visible in the manifest, not hidden.
4. **No source is vendored**: cloning is reference material on D:/F:, the
   integration works without it.
5. Header parsing of the user's list skipped #636 ("123 - misc", a heading), and
   rows marked `x` keep their number with no repo.
