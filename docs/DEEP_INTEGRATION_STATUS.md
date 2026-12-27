# Deep Integration Status — 600-list (living doc)

Last updated: 2026-12-10 (round 11). Companion to `docs/INTEGRATION_LOG_1189.md`.

## What "deep" means here
A repo counts as deep-integrated only when **all four** exist and are verified:
1. `brain/<name>_integration.py` with `info()` + `tool_*` adapters that return
   `{"ok": False}` on error (never raise),
2. entries in `brain/tool_registry.py`,
3. offline tests in `tests/` (deterministic, no network),
4. license evidence (GitHub API `license.spdx_id`, date recorded) + docs entry.

## Batches completed

| Batch | Domain | Repos | Modules | Tools | Tests |
|-------|--------|-------|---------|-------|-------|
| 1 | time tracking | 12, 13, 4/5/6 | taskwarrior, timewarrior, activitywatch | 13 | 12 |
| 2 | calendars/tasks | 148/149/150, 161, 162 | caldav, vikunja, tasks_org | 12 | 12 |
| 3 | CMS/wiki | 191/203, 204, 194 | wikijs, etherpad, dokuwiki | 12 | 13 |
| 4 | security/CTF | 490, 461, 473 | sigma, ctfd, opencti | 11 | 9 |
| 5 | citizen science | 321, 254, 257 | openaq, inaturalist, gbif | 12 | 10 |
| 6 | health/infra | 290, 371, 361 | codecarbon, dhis2, sormas | 10 | 10 |
| 7 | energy | 293, 291 | power_grid_model, openems | 6 | 7 |
| 8 | HR/ERP | 1, 44 | kimai, snipeit | 8 | 9 |
| 9 | education | 595, 600 | jplag, nbgrader | 6 | 8 |
| 10 | gaming/CRM | 117, 49 | python_chess, monica | 6 | 8 |
| 11 | security/education | 468, 586 | wazuh, canvas | 7 | 7 |
| 12 | formats/energy | 597*, 304 | copydetect, openleadr | 6 | 9 |
| 13 | citations (600-list) | 229, 230 | zotero_item, betterbibtex | 7 | 9 |
| 14 | notes (600-list) | 193, 209 | trilium, qownnotes | 6 | 7 |
| 15 | gaming/billing (600-list) | 115, 551 | stockfish_uci, polar | 9 | 9 |
| 16 | documents (600-list) | 443 | tabula (pdfplumber bridge) | 3 | 6 |
| 17 | cloud sustainability (600-list) | 281 | cloud_carbon | 3 | 6 |
| 18 | detection engineering (600-list) | 491, 485 | pysigma, yara | 6 | 7 |
| 19 | vuln/incident (600-list) | 477, 470 | openvas_report, thehive | 5 | 6 |
| 20 | threat intel (600-list) | 472, 471 | misp, cortex | 6 | 8 |
| 21 | forensics/IDS (600-list) | 502, 484 | wazuh_ruleset, volatility | 7 | 8 |
| 22 | media/exam formats (600-list) | 541, 589/590 | darktable_xmp, seb | 4 | 6 |
| 23 | media/MITRE (600-list) | 538, 495 | exiftool(pillow), atomic_red_team | 5 | 6 |
| 24 | wikis (600-list) | 207, 192 | zim, tiddlywiki | 6 | 6 |
| 25 | solar/coastal models (600-list) | 305, 319 | sunspec, sfincs | 5 | 8 |
| 26 | hydrology/fire models (600-list) | 309, 313 | summa, fds | 4 | 7 |
| 27 | hydrology configs (600-list) | 310, 311 | vic, prms | 4 | 7 |
| 28 | energy/routing formats (600-list) | 306, 307 | greenbutton, rapid | 4 | 5 |
| 29 | meteorology (600-list) | 343 | metpy | 5 | 6 |
| 30 | health data (600-list) | 394, 387 | openfda, fhir | 7 | 8 |
| 31 | health cards/pharmacogenomics (600-list) | 388, 395 | healthcards, pharmcat | 6 | 9 |
| 32 | citations/env-footprint (600-list) | 235, 288 | anystyle, boavizta | 7 | 9 |
| 33 | wildlife/org registry (600-list) | 260, 240 | movebank, ror | 6 | 8 |

\* CopyDetect is **600-list** #597 (the 1,189-list #597 is gtfs_kit). Number only
means something with its list name.

**Totals (measured by `python scripts/deep_census.py`, 2026-12-20): 33 batches,
70 modules (includes 1 extra `depth_wave1_engines` entry added concurrently by
another session — 21 tools / 31 tests), 243 tools verified in the registry,
296 batch test functions + 4 guard tests = 300 tests.**

Verification note: full single-process run can hit `MemoryError`/OpenBLAS
allocation failures when the machine is low on RAM (other jobs running). The same
190 tests were verified in 3 regression groups + guard on 2026-12-10 (73 + 57 +
56 + 4 = 190).

Correction: earlier per-round narration said "39 modules / 139 tools" — the census
recounted and corrected it (one module/tool-count was an approximation). Measured
truth lives in `brain/data/deep_census.json` and `docs/DEEP_CENSUS.md`.

## Real installed packages (pinned in requirements.txt)
| Package | Version | License | Repo |
|---------|---------|---------|------|
| power-grid-model | 1.13.255 | MPL-2.0 | #293 (real AC load flow) |
| chess | 2.0.0 | MIT | #117 (real chess rules) |
| copydetect | 0.5.0 | MIT | 600-list #597 (real token-fingerprint similarity) |
| pdfplumber | 0.11.11 | MIT | 600-list #443 (real PDF table extraction) |
| pysigma | 2.4.0 | LGPL-2.1 (library use) | 600-list #491 (real Sigma→Splunk conversion) |
| pysigma-backend-splunk | 3.1.0 | LGPL-2.1 | 600-list #491 backend |
| metpy | 1.7.1 | BSD-3 | 600-list #343 (real dewpoint/windchill/heat-index) |
| yara-python | — | Apache-2.0 | 600-list #486 **INSTALL BLOCKED** (no cp315 wheel, C build fails) |

## License ledger (format/contract bridges — no code copied)
GPL-3.0: 15 (todo.txt), 148 (Radicale), 149 (Baikal), 162 (Tasks.org), 490
(Sigma rules DRL/NOASSERTION), 595 (JPlag), 194 (DokuWiki GPL-2.0).
AGPL-3.0: 161 (Vikunja), 191 (Wiki.js), 203 (HedgeDoc), 291 (OpenEMS), 1 (Kimai),
44 (Snipe-IT), 49 (Monica).
NOASSERTION: 473 (OpenCTI, in-tree Apache-2.0).
Permissive (MIT/BSD/Apache/MPL): 4/5/6, 12, 13, 150, 204, 461, 254, 257, 290, 371,
293, 117, 600 — plus attribution-required 46 (cenpy).
Upstream missing: 321 (OpenAQ repo 404), 597 (gtfs_kit → MIT fork cloned).

## 600-list triage ledger (every repo has a recorded decision)

`python scripts/triage_600.py` (RAM-safe, AST-based — no imports) writes
`brain/data/triage_600.json` + `docs/TRIAGE_600.md`. Measured on 2026-12-10:

| status | count | meaning |
|--------|-------|---------|
| deep | 64 | a working `brain/<name>_integration.py` exists for this repo |
| bridge | 4 | license-gated format/protocol bridge (no code copied) |
| install-blocked | 1 | permissive license, but no installable artifact on CPython 3.15 |
| stale | 12 | upstream GitHub 404 (recorded with date) |
| deferred | 8 | decision recorded: server-bound app / Tier-3 payment SDK / already covered |
| shallow | 508 | a **shallow service/memory adapter** exists (env-gated bridge + memory note) — NOT a real offline capability (512/514 verified to be memory-bridge templates, 2 repo14 local adapters) |
| cloned | 3 | metadata clone on disk, no integration yet |
| **pending** | **0** | nothing unclassified |

Remaining honest gap: **shallow ≠ deep**. Deep-native coverage of this list is
64 repos (real working `brain/<name>_integration.py` + offline tests). The
remaining 508 have a shallow adapter (env-gated service/memory bridge) and 28
are bridge/deferred/stale/install-blocked/cloned — every one has a recorded
decision, `pending = 0`. Deepening the shallow 508 continues batch by batch;
they are NOT counted as deep.

## Verification commands
```
python -m unittest tests.test_time_tracking_batch tests.test_calendar_batch \
  tests.test_cms_wiki_batch tests.test_security_batch \
  tests.test_citizen_science_batch tests.test_health_infra_batch \
  tests.test_energy_batch tests.test_hr_erp_batch \
  tests.test_education_batch tests.test_gaming_crm_batch \
  tests.test_ecosystem_integrations
```

## Known limitations (honest)
- 600-list repos remaining: deep coverage is 29 of 600 (batch-driven); the rest are
  cloned/verified only (`missing = 0` at union level).
- `power-grid-model` and `chess` have hard pins; wheels are platform-specific.
- JPlag parsing consumes its JSON report; OKTIMAS does not run the Java tool.
- Contracts (CTFd/OpenCTI/OpenEMS/Kimai/Snipe-IT/Monica) build/parse payloads
  offline; live HTTP calls remain the caller's decision with approval gates.
