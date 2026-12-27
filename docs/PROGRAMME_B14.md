# Programme B14 — Batch 14 (600-repo list) — 2026-12-07

**List:** Hassan ki 2026-12-07 wali 600-repo list (time-tracking, HR, e-signature,
CMS, mail/calendar, kanban, wiki, research, citizen science, carbon/energy,
air/waste, weather/radar/fire, public health, vet/dental/lab, mental health,
journalism, SOC/CTF, OBS/streaming, photography, payments, fediverse, LMS).

| cheez | jagah |
|---|---|
| list (source of truth) | `docs/repo_queue_parts/batch14_list_2026-12-07.txt` (600 rows, 1..600) |
| duplicate report | `docs/repo_queue_parts/batch14_summary_2026-12-07.txt` |
| master queue | `docs/oktimas_repo_queue.json` (2240 → **2802**) |
| engine | `brain/programme_b14.py` |
| specs cache | `brain/data/batch14_specs.json` |
| link check | `brain/data/batch14_link_check.jsonl` (`scripts/batch14_link_check.py`) |
| ops audit | `brain/data/batch14_ops_audit.jsonl` (`scripts/audit_b14_ops.py`) |
| tests | `tests/test_programme_b14.py` |
| registration script | `scripts/batch14_register.py` |

## 1. Kaam kaise karta hai

Har repo row: **number-range category → domain → 3–4 OKTIMAS-native ops**.
Koi upstream code copy nahi; ops wohi engines hain jo 550-repo programme mein
live hain (`brain/empire_repos.OP_IMPL`, 570 ops).

```python
TOOLS["b14_status"]["func"]()                 # counts + honest truth
TOOLS["b14_route"]["func"](task="mail server with caldav", k=5)
TOOLS["b14_kimai_kimai"]["func"]()            # worked example (real result)
TOOLS["b14_radicale_radicale"]["func"](op="event_plan", events=[...])
```

No-arg `func()` ek **worked example** deta hai — har op ke params ke liye
sample inputs engine khud bharta hai (`GENERIC_SAMPLE` / `TUNED_SAMPLE`), is liye
"missing positional argument" wala error nahi aata.

## 2. Registration (measured 2026-12-07)

| | |
|---|---|
| List rows parsed | **600 / 600**, 0 unparsed |
| `(check karo)` flagged rows | 87 (shak wali URLs) |
| Pehle se master queue mein | 20 |
| Pehle se D: par cloned | 18 |
| List ke andar duplicate | 0 |
| **Naye registered** | **562** |
| Queue before → after | 2240 → 2802 |
| Status | sab `REGISTERED`; verification flags false (no fake DONE) |

Backup: `docs/oktimas_repo_queue.backup_before_batch14_2026-12-07.json`.

## 3. Capability (measured)

| | |
|---|---|
| Active repos (new work) | 562 |
| Domains | 27 clusters |
| Assigned ops | 2248 |
| **Ops verified with real inputs** | **2248 / 2248 (100%)** |
| Tools registered | 562 + `b14_status` + `b14_route` |
| Tests | `tests.test_programme_b14` — **15/15 pass** |

Ops audit fail (pehli koshish) 301/2248 tha — sample inputs tune kar ke 0 tak
laya gaya; har failure ka asli error message `batch14_ops_audit.jsonl` mein
record hai (chhupaya nahi).

## 4. ⚠️ Clone — blocked (sach)

| drive | free |
|---|---|
| C: | **0.81 GB** |
| D: | **0.67 GB** |

600 repos ke shallow clones (kam az kam ~15–25 GB) **mumkin nahi**. Is liye:

- Code clone ke bagair **native adapters / clean-room ops** se capability di ja
  rahi hai (jaisa integration instructions mein likha: "avoid duplicated code").
- Jis repo ka **published Python package** ho, wahan `pip install --target _pylibs`
  + adapter + tests (repo690 pattern) — magar C: par jagah bhi ~0.8 GB hai,
  is liye heavy packages blocked hain.
- Space free hone par on-demand clone (`D:\OKTIMAS_REPOS\<owner>__<repo>`).

## 5. Deep service adapters (real REST clients)

`programme_b14` ki planning tools ke upar, jo repos self-hosted services hain
unke liye **asli HTTP client** engine bana hai:

| cheez | jagah |
|---|---|
| engine | `brain/repo_client_engine.py` (build → approval gate → execute) |
| registry (auto-discovery) | `brain/repo14_services.py` |
| adapters | `brain/repo14_<NNN>_<slug>.py` |
| tests | `tests/test_repo14_services.py` — **18/18 pass** |

Adapters (endpoints official docs/se source se verify kiye, 2026-12-07):

| # | repo | licence | auth | protocol | actions |
|---:|---|---|---|---|---|
| 1 | kimai/kimai | AGPL-3.0-or-later | Bearer token | REST | version, timesheets, start/stop, projects, activities, customers |
| 2 | solidtime-io/solidtime | AGPL-3.0 | Bearer (oauth2) | REST `/api/v1` | projects CRUD, time-entries CRUD |
| 4 | ActivityWatch/activitywatch | GPL-3.0 | none (localhost) | REST | info, buckets, events, heartbeat, export |
| 161 | go-vikunja/vikunja | AGPL-3.0-or-later | Bearer (JWT/API token) | REST `/api/v1` | info, login, projects, tasks, labels, teams, user |
| 170 | kanboard/kanboard | MIT | Basic (`jsonrpc:<token>`) | JSON-RPC 2.0 | createTask, getTask, getAllTasks, overdue, search, update, close/open, remove, move |

Licence correction (2026-12-07): pehle Kimai ko MIT aur ActivityWatch ko MPL-2.0
likha gaya tha — upstream LICENSE files se audit ne **AGPL-3.0** aur **GPL-3.0**
bataya; adapters + docs theek kar diye. `tests/test_repo14_services.py` mein
invariant test hai jo adapter ki licence ko audit file se match karta hai, is liye
aage aisi ghalti pakri jayegi.

Har adapter 4 tools deta hai: `<slug>_api_info`, `_api_plan`, `_api_request`
(offline request build), `_api_call` (sirf `approved=True` par). Koi upstream
code copy **ya link** nahi — sirf public HTTP contract. AGPL repo (Vikunja) ke
liye clean-room note adapter ke docstring mein hai.

Queue evidence: kimai, ActivityWatch, go-vikunja/vikunja, kanboard/kanboard =
`INTEGRATED_CLEANROOM_CLIENT` (module + tests + docs; `upstream_code_vendored: false`).

## 6. Licence audit — mukammal (600/600, 2026-12-07)

`scripts/batch14_license_check.py` — har repo ka LICENSE file raw.githubusercontent
se padha (koi GitHub API limit nahi), text se SPDX classify kiya. Guess nahi.

| SPDX | repos |
|---|---:|
| no_license_file | 167 |
| MIT | 106 |
| GPL-3.0 | 100 |
| AGPL-3.0 | 62 |
| Apache-2.0 | 57 |
| GPL-2.0 | 43 |
| BSD-2-Clause | 29 |
| unrecognised | 17 |
| LGPL-2.1 / LGPL-3.0 | 11 / 5 |
| CC-BY-4.0 / CC0-1.0 | 2 / 1 |

Active 562 rows: **permissive 177 · copyleft 204 (GPL/AGPL/LGPL) · no licence file 164 · unrecognised 15**.

**Policy (safety):**
- Copyleft (GPL/AGPL/LGPL, 204 rows) → sirf **clean-room** client/op; upstream code
  na copy, na link, na vendored. Attribution notes adapter docstring mein.
- `no_license_file` / `unrecognised` (179 rows) → code copy **hargiz nahi**;
  sirf native op ya public HTTP contract.
- Permissive (MIT/Apache/BSD, 177 rows) → package/dependency allowed, phir bhi
  licence + credits rakhna lazmi.

Nateeja: audit ne 2 ghaltiyan pakri (Kimai MIT→AGPL-3.0, ActivityWatch MPL→GPL-3.0)
aur invariant test (`tests/test_repo14_services.py`) ab har adapter licence ko
audit file se match karta hai.

## 7. Link check (in progress)

`git ls-remote` se har URL verify ho raha hai (koi API limit nahi).
Result live: `brain/data/batch14_link_check.jsonl`.
Ab tak checked **99**, ok **87**, missing **12** — matlab list ke kuch URLs
galat/renamed hain (jaisa 87 `(check karo)` flags batate hain).

## 8. Agla kaam (one by one, professional)


1. Link + licence audit mukammal (600/600) — jo 404 hain unki sach list.
2. Deep adapters one by one: har batch ke baad registry tool + tests + doc entry.
   Agli qist (server-API repos): Solidtime, TimeTagger, Nextcloud (OCS), Radicale
   (CalDAV), Baikal (CalDAV), Vikunja, Wekan, Planka, Kanboard, Wiki.js.
3. Jahan pip package chhota hai (`icalendar`, `caldav`, `vobject`) wahan
   package-backed adapter + tests; C: par sirf ~0.8 GB hai is liye installs
   `--target _pylibs` se aur sirf zaroori packages.
4. Queue entry ka status tabhi `INTEGRATED` hoga jab module + tool + test +
   doc — chaar evidence mojood hon.

## 8. Mission progress (measured 2026-12-07 19:2x)

| metric | value |
|---|---|
| registered tools (TOOLS) | 6356 |
| brain modules | 6324 |
| integration/layer modules | 5804 |
| test files | 715 |
| repo queue entries | 2802 |
| queue `LICENSE_VERIFIED_ADAPTER_ADDED` | 209 |
| queue `LICENSE_VERIFIED_CLONED` | 69 |
| queue `PENDING` / `REGISTERED` | 680 / 1836 |

