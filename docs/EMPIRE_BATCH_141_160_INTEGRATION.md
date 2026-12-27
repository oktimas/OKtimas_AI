# Empire Batch #141–#160 — Hassan's email / calendar / task stack (2026-12-17)

**List**: the 20 rows Hassan gave as numbers **141–160** (email parsing & APIs,
calendar/recurrence/CalDAV sync, tasks & productivity, email delivery/parsing/
marketing).

Source of truth: [`brain/data/empire_user_list_141_160.txt`](../brain/data/empire_user_list_141_160.txt)
(exact order, never renumbered; every row keeps Hassan's original number).

**TL;DR** — all 20 rows are accounted for with live evidence: **9 were already
integrated by earlier lists** (never re-integrated), **11 are new and are now
native OKTIMAS integrations**, **0 rows have no verifiable upstream repo**.
Row **141** was pasted as `SpamScanner/mail-parser` (GitHub 404); it is resolved
by an explicit owner-typo alias to `SpamScope/mail-parser` (Apache-2.0) and the
404 + resolved evidence are both saved. All 11 new rows have **real licence-file
proof**. **25/25 batch tests pass**, related tests **89/89 OK**, and
`python scripts/verify.py --allow-onedrive` is **GREEN** (registry 25,823 tools
/ 0 unavailable, empire 9,001 rows / 0 drift, anchor prefix ok, 20/20 resilience).

---

## 1. What was verified (evidence, not claims)

| Step | Command | Result |
|---|---|---|
| Live GitHub check of all 20 rows | `python scripts/verify_batch_141_160_urls.py --recheck` | **20/20 `ok`**; row 141 listed 404 → alias resolved; 2 upstream renames recorded |
| Coverage vs existing manifest | `python scripts/resolve_batch_141_160_coverage.py` | **9 integrated · 11 new · 0 missing · 0 error** |
| Licence file proof | `python scripts/resolve_batch_141_160_licenses.py` | **11/11 read from real upstream licence files**, 0 metadata-only |
| Curated specs + programme | `python scripts/gen_batch_141_160_specs.py` | 11 specs, 20-slug batch programme |
| Seed into the manifest | `python scripts/seed_batch_141_160_specs.py` | +11 rows (nums 8991–9001), 550-row anchor untouched |
| Build modules | `python scripts/build_batch_141_160_integrations.py` | 11 modules, `--check` 0 stale |
| Batch tests | `python -m unittest tests.test_empire_batch_141_160` | **25/25 OK** |
| Related tests | `python -m unittest tests.test_empire_batch_141_160 tests.test_empire_550 tests.test_empire_batch_210` | **89/89 OK** |
| Health gate | `python scripts/verify.py --allow-onedrive` | **GREEN** — 25,823 tools / 0 unavailable; empire 9,001 rows; 1,167 ops; anchor ok; resilience 20/20 |

Machine-readable artefacts:

* [`brain/data/empire_batch_141_160_url_check.json`](../brain/data/empire_batch_141_160_url_check.json) — per-row GitHub answer (full_name, license, size, archived, default_branch, description, stars) + alias/rename resolution
* [`brain/data/empire_batch_141_160_status.json`](../brain/data/empire_batch_141_160_status.json) — per-row verdict (`integrated` / `new` / `missing`) + owning list/module for integrated rows
* [`brain/data/empire_batch_141_160_licenses.json`](../brain/data/empire_batch_141_160_licenses.json) — licence + evidence URL per new row

### Row 141 resolution (disclosed, not hidden)

`SpamScanner/mail-parser` → GitHub API **404**. The matching real project is
`SpamScope/mail-parser` (Apache-2.0, Python email parsing library, default
branch `develop`), verified live. The URL-check file keeps `slug` =
`SpamScanner/mail-parser`, `listed_status: not-found`,
`resolution: owner-typo-alias`, `canonical/full_name: SpamScope/mail-parser`,
`alias_target`, `alias_reason`, `listed_http`, and
`resolved_listed_status: ok`. The manifest row records `listed_as` +
`resolution: "owner-typo-alias"` + `resolution_note`; the tracker exposes it
via `aliases`.

### Upstream renames recorded

| # | Listed as | Canonical today | Verdict / owning list |
|---|---|---|---|
| 145 | `collective/icalendar` | `PyCalendar/icalendar` | integrated — owned by list **948** as `collective/icalendar` (not re-seeded) |
| 153 | `johannesjo/super-productivity` | `super-productivity/super-productivity` | integrated — owned by list **1000** as `johannesjo/super-productivity` (not re-seeded) |

## 2. The 11 new integrations

Each is a clean-room adapter (`brain/empire_<owner>_<repo>_integration.py`)
with the standard contract — `is_*_available()`, `*_get_info()`,
`*_memory_add()`, `*_memory_search()`, `*_run(op=...)` — dispatching to the
shared native engines. **No upstream source code is copied**, and **no new
domain or op was invented**: every row maps onto existing empire vocabulary
(`email-server`, `datetime`, `scheduling`, `task-queue`), so this batch adds
**zero duplicated algorithm code and zero new dependencies**.

| # | Repo | Canonical | Domain | Licence (file proof) | Evidence file | Ops (besides `demo`) |
|---|---|---|---|---|---|---|
| 141 | `SpamScanner/mail-parser` → `SpamScope/mail-parser` | `SpamScope/mail-parser` | email-server | Apache-2.0 | `LICENSE.txt` | `mail_plan`, `mail_auth_check`, `mail_budget` |
| 142 | `mailgun/talon` | `mailgun/talon` | email-server | Apache-2.0 | `LICENSE` | `mail_plan`, `mail_auth_check`, `mail_budget` |
| 143 | `postalsys/emailengine` | `postalsys/emailengine` | email-server | **LicenseRef-EmailEngine-3.1** (proprietary commercial) | `LICENSE_EMAILENGINE.txt` | `mail_plan`, `mail_auth_check`, `mail_budget` |
| 144 | `nylas/nylas-python` | `nylas/nylas-python` | email-server | MIT | `LICENSE` | `mail_plan`, `mail_auth_check`, `mail_budget` |
| 146 | `python-caldav/caldav` | `python-caldav/caldav` | datetime | Apache-2.0 (dual `GPL-3.0-or-later OR Apache-2.0`) | `COPYING.APACHE` | `time_plan`, `tz_check`, `duration_budget` |
| 147 | `kewisch/ical.js` | `kewisch/ical.js` | datetime | MPL-2.0 | `LICENSE` | `time_plan`, `tz_check`, `duration_budget` |
| 148 | `jkbrzt/rrule` | `jkbrzt/rrule` | datetime | BSD-3-Clause | `LICENCE` | `time_plan`, `tz_check`, `duration_budget` |
| 149 | `pimutils/khal` | `pimutils/khal` | scheduling | MIT | `COPYING` | `cron_check`, `schedule_plan`, `queue_plan`, `retry_policy` |
| 150 | `pimutils/vdirsyncer` | `pimutils/vdirsyncer` | datetime | BSD-2-Clause | `LICENSE` | `time_plan`, `tz_check`, `duration_budget` |
| 151 | `GothenburgBitFactory/taskwarrior` | `GothenburgBitFactory/taskwarrior` | task-queue | MIT | `LICENSE` | `task_queue_plan`, `queue_check`, `backlog_budget` |
| 155 | `nodemailer/mailparser` | `nodemailer/mailparser` | email-server | MIT | `LICENSE` | `mail_plan`, `mail_auth_check`, `mail_budget` |

Module names:

* `brain/empire_spamscope_mail_parser_integration.py`
* `brain/empire_mailgun_talon_integration.py`
* `brain/empire_postalsys_emailengine_integration.py`
* `brain/empire_nylas_nylas_python_integration.py`
* `brain/empire_python_caldav_caldav_integration.py`
* `brain/empire_kewisch_ical_js_integration.py`
* `brain/empire_jkbrzt_rrule_integration.py`
* `brain/empire_pimutils_khal_integration.py`
* `brain/empire_pimutils_vdirsyncer_integration.py`
* `brain/empire_gothenburgbitfactory_taskwarrior_integration.py`
* `brain/empire_nodemailer_mailparser_integration.py`

### Licence handling (explicit)

* **MIT / Apache-2.0 / BSD-2-Clause / BSD-3-Clause / MPL-2.0**: compatible with
  clean-room attribution; licence provenance URL kept on every module and
  manifest row.
* **`python-caldav/caldav`**: dual-licensed
  `GPL-3.0-or-later OR Apache-2.0` (confirmed in `pyproject.toml` and both
  `COPYING.APACHE` / `COPYING.GPL`). The **Apache-2.0 option** is recorded,
  proven from `COPYING.APACHE` by the audited classifier; no GPL code copied.
* **`postalsys/emailengine`**: custom proprietary **EmailEngine License
  Agreement v3.1** (Postal Systems OÜ), no SPDX id, `NOASSERTION` from GitHub
  API. Recorded honestly as `LicenseRef-EmailEngine-3.1`,
  `license_verified: true` with `LICENSE_EMAILENGINE.txt` evidence and a
  `license_detail` stating proprietary/commercial + clean-room attribution
  only, **no upstream code copied**. Running the upstream EmailEngine requires
  a commercial licence; this OKTIMAS module is an independent house
  implementation of the public capability contract.
* **No upstream source was copied** anywhere in this batch (native-offline
  tier only); attribution headers carry the upstream URL, licence and evidence.

## 3. What "already integrated" means (the 9 untouched rows)

Those rows belong to earlier lists and are **not touched** — no second module,
no second manifest row, no duplicate canon entry. `brain/user_batch_141_160.py`
reports each with `programme_slug`, `list_id` and the owning `module`:

| # | Row | Owning list | Manifest slug | Module |
|---|---|---|---|---|
| 145 | `collective/icalendar` | 948 | `collective/icalendar` | `brain/empire_collective_icalendar_integration.py` |
| 152 | `go-vikunja/vikunja` | 760 | `go-vikunja/vikunja` | `brain/empire_go_vikunja_vikunja_integration.py` |
| 153 | `johannesjo/super-productivity` | 1000 | `johannesjo/super-productivity` | `brain/empire_johannesjo_super_productivity_integration.py` |
| 154 | `nodemailer/nodemailer` | 920 | `nodemailer/nodemailer` | `brain/empire_nodemailer_nodemailer_integration.py` |
| 156 | `Mailtrain-org/mailtrain` | 650c | `Mailtrain-org/mailtrain` | `brain/empire_mailtrain_org_mailtrain_integration.py` |
| 157 | `knadh/listmonk` | 650c | `knadh/listmonk` | `brain/empire_knadh_listmonk_integration.py` |
| 158 | `pentacent/keila` | 650c | `pentacent/keila` | `brain/empire_pentacent_keila_integration.py` |
| 159 | `mautic/mautic` | 650c | `mautic/mautic` | `brain/empire_mautic_mautic_integration.py` |
| 160 | `mjmlio/mjml` | 920 | `mjmlio/mjml` | `brain/empire_mjmlio_mjml_integration.py` |

Note: the batch programme uses the owning slug for integrated rows (so renamed
upstream names do not create phantom canon entries); new rows use the verified
canonical slug.

## 4. Files added / changed

**Added**

* `brain/data/empire_user_list_141_160.txt` — the 20-row list (source of truth)
* `brain/data/empire_batch_141_160_{url_check,status,licenses}.json` — evidence
* `brain/lesson_141_160_specs.py` — curated domain + summary for the 11 new rows
* `brain/programme_lesson_141_160.py` — 20 batch slugs (deduped by the canon)
* `brain/user_batch_141_160.py` — provenance tracker + `user_batch_141_160` tool
* `brain/empire_<owner>_<repo>_integration.py` ×11 (listed above)
* `scripts/verify_batch_141_160_urls.py`
* `scripts/resolve_batch_141_160_coverage.py`
* `scripts/resolve_batch_141_160_licenses.py`
* `scripts/gen_batch_141_160_specs.py`
* `scripts/seed_batch_141_160_specs.py`
* `scripts/build_batch_141_160_integrations.py`
* `tests/test_empire_batch_141_160.py` (25 tests)
* `docs/EMPIRE_BATCH_141_160_INTEGRATION.md` (this file)

**Changed**

* `brain/programme_canon.py` — append the `programme_lesson_141_160` block
  (additive, try/except guarded, after #210)
* `brain/tool_registry.py` — register read-only tracker `user_batch_141_160`
* `brain/data/empire_specs.json` — 11 new rows (nums 8991–9001,
  `list_id: "141_160"`), 550-row anchor prefix unchanged; timestamped backup
  written at `brain/data/empire_specs.json.20261217_162042`

## 5. How to use it

```powershell
# whole-batch status (rows, new, integrated, missing, licence proof)
python -c "from brain.user_batch_141_160 import tool_user_batch_141_160 as t; print(t())"

# aliases / owner-typo resolution
python -c "from brain.user_batch_141_160 import tool_user_batch_141_160 as t; print(t(action='aliases'))"

# one repo's capability surface
python -c "from brain.empire_python_caldav_caldav_integration import INFO; print(INFO['ops'])"

# run an op (deterministic, offline, no upstream install needed)
python -c "from brain.empire_python_caldav_caldav_integration import python_caldav_caldav_run as r; print(r(op='time_plan', goal='sync weekly calendar', target='caldav'))"

# memory namespace per repo
python -c "from brain.empire_spamscope_mail_parser_integration import spamscope_mail_parser_memory_add as a, spamscope_mail_parser_memory_search as s; a('parsed 120 messages from INBOX'); print(s('INBOX'))"
```

Agent-facing: each of the 11 repos is a registry tool
`empire_<owner>_<repo>` with `op` + shared params, plus tracker
`user_batch_141_160` (`status | sections | new | integrated | missing |
aliases | licence <num>`).

## 6. Known limitations (honest)

1. **Native-offline tier**: these adapters plan, validate, budget and check
   against each repo's public contract; they do not execute the upstream
   programs. Running real upstream EmailEngine requires a commercial licence
   and an explicit install/approval step.
2. **Row 141** was not a real GitHub path as pasted (`SpamScanner/mail-parser`
   → 404). Integration uses the verified alias `SpamScope/mail-parser`; if that
   was not the intended repo, tell me and the row can be corrected without
   touching the other 10.
3. **`postalsys/emailengine`** is proprietary (not open source). No code or
   licence text is vendored; only public capability metadata + original code.
   The module is explicitly marked `LicenseRef-EmailEngine-3.1`.
4. **`python-caldav/caldav`** is dual GPL-3.0-or-later/Apache-2.0; Apache-2.0
   was chosen for compatibility. No GPL-only code path is used.
5. **Legacy overlapping modules** exist in the repo from earlier non-empire
   work (e.g. `brain/taskwarrior_integration.py`, `brain/caldav_integration.py`,
   etc.). They were not modified or removed; the empire manifest/tool namespace
   is separate and follows the established `empire_*` contract.
6. **Full test suite** was not re-run for this batch; only the targeted batch
   tests (25/25), related empire tests (89/89) and the full verify gate were
   run. Earlier batches documented unrelated pre-existing failures in other
   test modules; nothing unrelated was touched here.
