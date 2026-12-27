# EMPIRE BATCH 650C — AI serving / RAG / MCP / automation stack (2026-12-10)

Hassan ki **aathwi list** (#1–#650) — serving engines, gateways, SDKs, evals, RAG
stacks, vector stores, MCP servers, workflow engines, ERP/CRM/e-commerce, health,
education, voice, browser/desktop automation, media, network-privacy.

Sab kuch **native-offline tier**: OKTIMAS khud planning / validation / estimation
karta hai, upstream ka source code **copy nahi** hota (attribution-only).

---

## 1. Source of truth

| | |
|---|---|
| List file | `brain/data/empire_user_list_650c.txt` — 650 rows, exact, never renumbered |
| Format | `num|owner/repo|flag` — `q` = Hassan ne "check karo" likha, `x` = koi open-source repo nahi |
| Loader | `brain/user_batch_650c.py` |
| List id | `650c` (manifest rows carry it) |

## 2. Resolution honesty (koi slug andaza se nahi)

| outcome | rows | matlab |
|---|---|---|
| `direct` | 89 | jaisa likha tha waisa hi GitHub par mojood |
| `alias` | 455 | likha hua slug 404 tha, label ke peeche wala asli repo verify hua (e.g. #510 "OmniParser Demo" → `microsoft/OmniParser`) |
| `none` | **106** | koi verifiable upstream repo nahi — **report kiya, banaya nahi** |

`526` unique slugs (18 rows doosri rows ka duplicate hain) → sab manifest me hain.
In me se **199 slugs pehle ki lists (548/760/905/920/948/650/650b) ke paas pehle
se thay** — unka maalik wahi list hai, dobara integrate nahi kiya (duplicate code
nahi). **327 naye rows** is batch ne seed kiye.

Evidence files:
* `brain/data/empire_batch_650c_url_check.json` (GitHub API per row)
* `brain/data/empire_batch_650c_aliases.json` (verified aliases)
* `scripts/verify_lesson_650c_urls.py`, `scripts/resolve_lesson_650c_aliases.py`

## 3. Licence truth (file proof, andaza nahi)

`scripts/resolve_lesson_650c_licenses.py` har row ke liye asli **LICENSE file**
parhta hai (raw.githubusercontent.com — API rate limit nahi), phir audited
classifier (`brain/license_detect.py`) se SPDX nikalta hai. Sirf wahi licence
`verified` hai jo file se parhi gayi.

| license_source | rows | matlab |
|---|---|---|
| `file` | **288** | asli LICENSE file parhi gayi (verified) |
| `api-metadata` | 11 | GitHub ne spdx bataya, file nahi mili — **verified nahi** |
| `none` | 28 | koi LICENSE file nahi aur GitHub bhi kuch nahi bataya |

**288 / 327 verified**, 39 bagsair proof (saaf nazar aate hain).

| licence | rows | licence | rows |
|---|---|---|---|
| MIT | 109 | BSD-2-Clause | 5 |
| Apache-2.0 | 99 | GPL-2.0 | 5 |
| AGPL-3.0 | 33 | LGPL-3.0 | 2 / ISC 2 |
| GPL-3.0 | 28 | CC-BY-4.0, LGPL-2.1, MPL-2.0, EUPL-1.2 | 1 each |
| **unverified** | **28** | BSD-3-Clause | 12 |

**Licence compatibility verdict:** copyleft rows (AGPL 33 / GPL-3 28 / GPL-2 5 /
LGPL 3) block karne ki zaroorat nahi, kyunki **upstream ka ek line bhi copy nahi
hota** — hum sirf public contract (README/API) se apna code likhte hain. Har
generated module ke docstring me upstream URL + licence + "no upstream source is
copied" likha hai. Agar kabhi upstream code vendor karna ho to pehle licence
check lazmi hai.

Ledger: `brain/data/empire_lesson_650c_licenses.json` (526 slugs, evidence URL ke sath).

## 4. Kya add hua

**327 native modules** — `brain/empire_<owner>_<repo>_integration.py`
(`scripts/build_lesson_650c_integrations.py` se generated). Har module:

```python
is_<id>_available()            -> True            # native offline, koi install nahi
<id>_get_info()                -> dict            # slug, licence, domain, ops, link_status
<id>_memory_add/search()                          # per-repo memory namespace
<id>_run(op="demo", **kwargs)  -> dict            # koi bhi op, deterministic
```

**8 naye domains + 32 naye ops** (`brain/empire_domains_lesson_650c.py`),
`brain/empire_impl_lesson_650c.py` paanch shared engines (plan, budget, check,
matrix, schema) ko bind karta hai — **naya algorithm code zero**, duplicate zero.

| domain | ops |
|---|---|
| `ai-gateway` | `route_model`, `fallback_plan`, `cost_estimate`, `rate_limit_plan` |
| `spreadsheet` | `sheet_plan`, `formula_check`, `pivot_plan`, `range_plan` |
| `erp-suite` | `module_map`, `stock_plan`, `payroll_plan`, `ledger_plan` |
| `email-marketing` | `campaign_plan`, `deliverability_check`, `list_hygiene`, `send_budget` |
| `feature-flags` | `flag_plan`, `rollout_pct`, `exposure_audit`, `variant_assign` |
| `desktop-automation` | `action_plan`, `selector_strategy`, `window_map`, `risk_check` |
| `notification` | `channel_plan`, `escalation_plan`, `quiet_hours`, `dedup_plan` |
| `game-library` | `library_scan`, `playtime_stats`, `metadata_match`, `backup_plan` |

## 5. Files

**Added**
* `brain/user_batch_650c.py`, `brain/lesson_650c_specs.py`,
  `brain/programme_lesson_650c.py`, `brain/empire_domains_lesson_650c.py`,
  `brain/empire_impl_lesson_650c.py`
* 327 × `brain/empire_*_integration.py`
* `tests/test_empire_batch_650c.py`
* `scripts/{verify_lesson_650c_urls,resolve_lesson_650c_aliases,gen_lesson_650c_specs,gen_programme_lesson_650c,seed_lesson_650c_specs,apply_lesson_650c_license_facts,build_lesson_650c_integrations,clone_batch_650c}.py`
* `brain/data/empire_user_list_650c.txt`, `empire_batch_650c_url_check.json`,
  `empire_batch_650c_aliases.json`, `empire_lesson_650c_licenses.json`

**Changed**
* `brain/empire_repos.py` — domain/op merge (`L650C_DOMAINS_LOADED`)
* `brain/programme_canon.py` — canon me batch 650c
* `brain/data/empire_specs.json` — 5330 → 5344 rows (327 naye + doosri list ke rows)
* `brain/tool_registry.py` — `user_batch_650c` tracker tool

## 6. Agent kaise use kare

```python
from brain.tool_registry import TOOLS
TOOLS["user_batch_650c"]["func"]("status")      # 650 rows, 526 unique, 106 no-upstream
TOOLS["user_batch_650c"]["func"]("resolve", num=1)   # bentoml/BentoML + licence
TOOLS["empire_sciphi_ai_r2r"]["func"]("demo")   # per-repo capability (17988 tools total)
```

Har repo ka tool registry me khud banta hai: `empire_<owner>_<repo>`
(327/327 mojood — check: `brain.empire_repos.tools()`).

## 7. Evidence / verification

```
python -m unittest tests.test_empire_batch_650c          # 25/25 OK (2026-12-10 19:39)
python -m unittest tests.test_empire_semantics_650c      # 3/3 OK  (32 value-level invariants)
python scripts/build_lesson_650c_integrations.py --check # stale 0
python scripts/gen_lesson_650c_semantics.py --check      # up to date
python scripts/apply_lesson_650c_license_facts.py --dry-run
python scripts/verify.py --allow-onedrive                # GREEN
```

## 8. Limitations (honest)

1. **Clones abhi bhi adhoore** — D: par is waqt **30.17 GB** free hai (git history
   hatane ke baad: 1770 clones ka `.git` gaya, source tree safe, restore manifest
   mojood), magar is list ke full clones ka estimate **150.3 GB** hai. Is liye
   integration metadata + capability tier par khari hai. Selective clone
   (`scripts/clone_batch_650c.py`) ab chal sakta hai.
2. **106 rows ka koi upstream repo nahi** — inhe integrate nahi kiya, sirf report.
3. **39 rows ka licence proof nahi** — 11 me sirf GitHub ka summary (`api-metadata`),
   28 me LICENSE file hi nahi. Inko verified nahi kaha gaya.
4. Ops deterministic planning/validation/estimation hain — upstream binary nahi
   chalate (ye tier-by-tier design hai, jhoot nahi).
5. **Shared file race**: is workspace me kai sessions/agents ek hi waqt
   `brain/data/empire_specs.json` aur `repo_cards.json` likhte hain. Ek baar
   licence fields overwrite hue; dono scripts idempotent hain — dobara chalane
   par facts wapas aa jate hain (recovery commands section 7).
6. Machine ki RAM 7.6 GB hai; bhaari parallel jobs par test run `MemoryError`
   de sakta hai. Disk free hone se pagefile saans le raha hai, magar concurrency
   control (ek waqt ek writer) ab bhi zaroori hai.
