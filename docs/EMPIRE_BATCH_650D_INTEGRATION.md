# EMPIRE BATCH 650D — dev tooling / editors / mobile / game & 3D / homelab / IaC / security / docs / commerce

Hassan ki **nauwin list** (#1–#650, 2026-12-10) — GitHub Actions, VSCode/Neovim/Emacs,
Flutter/React Native, desktop & notes apps, game engines, Blender/3D, audio &
creative coding, homelab & IoT, embedded firmware, Terraform/Kubernetes &
supply-chain, observability, security & DFIR, docs tooling, API specs, e-commerce.

Sab kuch **native-offline tier**: OKTIMAS khud planning / validation / estimation
karta hai, upstream ka source code **copy nahi** hota (attribution-only).

---

## 1. Source of truth

| | |
|---|---|
| List file | `brain/data/empire_user_list_650d.txt` — 650 rows, exact, never renumbered |
| Format | `num|owner/repo|flag` — `q` = Hassan ne "check karo" likha |
| Loader | `brain/user_batch_650d.py` |
| List id | `650d` (manifest rows carry it) |

## 2. Resolution honesty (koi slug andaza se nahi)

| outcome | rows | matlab |
|---|---|---|
| `direct` | **450** | jaisa likha tha waisa hi GitHub par mojood |
| `alias` | **111** | likha hua slug 404 tha, asli repo live `GET /repos` se verify hua |
| `none` | **89** | 71 row ka koi repo nahi mila + 18 row ka project GitHub par hi nahi (official home document kiya) |

**554 unique slugs** — sab manifest me hain. In me se **70 slugs pehle ki lists**
(547/760/905/920/948/650/650b/650c) ke paas pehle se thay — unka maalik wahi list
hai, **dobara integrate nahi kiya** (duplicate code zero). **484 naye rows** is
batch ne seed kiye.

Evidence files:
* `brain/data/empire_batch_650d_url_check.json` — GitHub API per row (450 ok / 200 404)
* `brain/data/empire_batch_650d_aliases.json` — search candidates for the 200 404s
* `brain/data/empire_batch_650d_manual_a.json`, `..._manual_b.json` — two verified
  resolution passes (owner listing + monorepo + subpath-parent + org-move evidence)
* `brain/data/empire_batch_650d_manual.json` — merged, live-revalidated ledger
* scripts: `verify_lesson_650d_urls.py`, `resolve_lesson_650d_aliases.py`,
  `apply_lesson_650d_aliases.py`

### 18 rows jinka GitHub repo hi nahi (official home document kiya)

| row | listed | official home |
|---|---|---|
| 48 | gitea/act_runner | https://gitea.com/gitea/act_runner |
| 49 | forgejo/runner | https://codeberg.org/forgejo/runner |
| 70 | devsense/phptools-vscode | VS Marketplace (closed source) |
| 84 | snowflakedb/vscode-ext | VS Marketplace `snowflake.snowflake-vsc` (closed source) |
| 269 | excalidraw/excalidraw-plus | https://plus.excalidraw.com (commercial) |
| 277 | inkscape/extensions | https://gitlab.com/inkscape/extensions |
| 365/368/369 | machin3tools / DECALmachine / MESHmachine docs | https://machin3.io (paid addons) |
| 366 | machin3tools/HardOps-docs | https://hardops-manual.readthedocs.io |
| 371 | poliigon/material-converter | https://poliigon.com (commercial) |
| 376 | kenneyNL/assets | https://kenney.nl/assets (CC0 downloads, not a repo) |
| 398 | collabora/monado-docs | https://gitlab.freedesktop.org/monado/monado |
| 428 | SquareLineUp/examples | https://squareline.io (commercial) |
| 539 | Graylog2/graylog-contentpacks | https://marketplace.graylog.org |
| 545 | BetterStackHQ/uptime-api | https://betterstack.com/uptime (SaaS API) |
| 547 | glitchtip/helm-chart | https://gitlab.com/glitchtip/glitchtip-helm-chart |
| 593 | inetsim/docs | https://www.inetsim.org/documentation.html |

## 3. Licence truth (andaza nahi)

Do level ki truth, dono evidence-based:

* pehle GitHub ke `license.spdx_id` se `api-metadata` (guess nahi);
* phir jab clones aa gaye, `scripts/apply_clone_licenses_*.py` ne **asli LICENSE
  file** parh kar upgrade kiya — **404 / 484 rows file-verified**, baqi **80
  `unverified`** (jin me LICENSE file hi nahi mili).

Copyleft rows (GPL/AGPL) block nahi karte kyunki **upstream ka ek line bhi copy
nahi hota**; har generated module ke docstring me upstream URL + licence +
"no upstream source is copied" likha hai.

| licence | rows | licence | rows |
|---|---|---|---|
| MIT | 208 | AGPL-3.0 | 5 |
| Apache-2.0 | 115 | CC-BY-4.0 / BSD-2-Clause / LGPL-2.1 | 4 each |
| **unverified** | **80** | MPL-2.0 / CC0-1.0 | 3 each |
| GPL-3.0 | 28 | EPL-2.0 | 2 |
| BSD-3-Clause | 14 | LGPL-3.0 | 1 |
| GPL-2.0 | 13 | | |

## 4. Kya add hua

**484 native modules** — `brain/empire_<owner>_<repo>_integration.py`
(`scripts/build_lesson_650d_integrations.py` se generated). Har module:

```python
is_<id>_available()            -> True            # native offline, koi install nahi
<id>_get_info()                -> dict            # slug, licence, domain, ops, link_status
<id>_memory_add/search()                          # per-repo memory namespace
<id>_run(op="demo", **kwargs)  -> dict            # koi bhi op, deterministic
```

**2 naye domains + 8 naye ops** (`brain/empire_domains_lesson_650d.py`):
`brain/empire_impl_lesson_650d.py` paanch shared engines (plan, budget, check,
matrix, schema) ko bind karta hai — **naya algorithm code zero**, duplicate zero.

| domain | ops |
|---|---|
| `iac-terraform` | `tf_module_plan`, `tf_plan_review`, `tf_state_budget`, `tf_var_matrix` |
| `embedded-firmware` | `fw_board_plan`, `fw_firmware_check`, `fw_flash_budget`, `fw_pin_map` |

Baqi 30 domains pehle se mojood thay aur reuse hue: mobile-framework (99 repos),
editor-ide (96), cicd-pipeline (48), game-engine (39), kubernetes (34),
observability (33), security-ops (24), e-commerce (17), dfir-forensics (16),
3d-cad (13), api-spec (12), self-hosting (11), home-automation (10),
docs-tooling (10), desktop-app (9), notes (9), supply-chain (8), web-3d,
embedded-firmware, iot-home, malware-analysis, runtime-security, test-automation,
baas-cms, dashboard-app, simulation, diagramming, daw-audio, music-programming,
live-coding, media-libs, web-animation, image, music-library, general.

## 5. Files

**Added**
* `brain/user_batch_650d.py`, `brain/lesson_650d_specs.py`,
  `brain/programme_lesson_650d.py`, `brain/empire_domains_lesson_650d.py`,
  `brain/empire_impl_lesson_650d.py`
* 484 × `brain/empire_*_integration.py`
* `tests/test_empire_batch_650d.py` (26 tests)
* `scripts/{verify_lesson_650d_urls,resolve_lesson_650d_aliases,apply_lesson_650d_aliases,gen_lesson_650d_specs,gen_programme_lesson_650d,seed_lesson_650d_specs,build_lesson_650d_integrations,clone_batch_650d}.py`
* `brain/data/empire_user_list_650d.txt`, `empire_batch_650d_url_check.json`,
  `empire_batch_650d_aliases.json`, `empire_batch_650d_manual_a.json`,
  `empire_batch_650d_manual_b.json`, `empire_batch_650d_manual.json`,
  `empire_batch_650d_candidates_report.txt`
* `docs/EMPIRE_BATCH_650D_INTEGRATION.md`, `docs/EMPIRE_BATCH_650D_RESOLVER_A.md`,
  `docs/EMPIRE_BATCH_650D_RESOLVER_B.md`

**Changed**
* `brain/empire_repos.py` — domain/op merge (`L650D_DOMAINS_LOADED`)
* `brain/programme_canon.py` — canon me batch 650d
* `brain/data/empire_specs.json` — 484 naye rows (`list_id: 650d`)
* `brain/tool_registry.py` — `user_batch_650d` tracker tool

## 6. Agent kaise use kare

```python
from brain.tool_registry import TOOLS
TOOLS["user_batch_650d"]["func"]("status")          # 650 rows, 554 unique, 89 no-upstream
TOOLS["user_batch_650d"]["func"]("resolve", num=1)  # actions/checkout + licence
TOOLS["empire_actions_checkout"]["func"]("demo")    # per-repo capability
```

Har repo ka tool registry me khud banta hai: `empire_<owner>_<repo>`
(554/554 mojood — `brain.empire_repos.tools()`).

## 7. Evidence / verification

```
python -m unittest tests.test_empire_batch_650d        # 26/26 OK
python scripts/build_lesson_650d_integrations.py --check   # stale 0
python scripts/apply_lesson_650d_aliases.py            # 111 aliases, 0 dropped
python scripts/clone_batch_650d.py --verify            # per-repo rev-parse check
```

## 8. Clones (storage ki sachchai)

Machine par measured: C:/D:/F: + Google-Drive rclone mounts — is list ke full
shallow clones = **~108-121 GB**, jo ikatthi local space me fit nahi hote. Is liye
clone do tier me hai (`scripts/clone_batch_650d.py`):

| tier | kya | kahan | kitne |
|---|---|---|---|
| **source** | `git clone --depth 1` — asli working tree | `D:\OKTIMAS_REPOS_650D_SRC` + `F:\...` | **367** |
| **metadata** | `git clone --bare --depth 1 --filter=tree:0` — HEAD/branch clone | `C:\OKTIMAS_REPOS_650D_META`, `F:\...` | **187** |

**554 / 554 unique slugs ka clone mojood hai**, aur
`python scripts/clone_batch_650d.py --verify` → **554 ok, 0 bad** (har clone
`git rev-parse HEAD` se check).

**Cloud archive (15 GB drives)**: `scripts/archive_clones_650d.py` clones ko
tar.gz bana kar CloudStoreX ke 15 GB drives (Y:/Z:/W:/T:/V:/U:/O:/G: —
`OKTIMAS_650D_CLONES/`) par upload karta hai; MEGA (`mega:OKTIMAS_BACKUP/650d_clones`)
overflow/backup target hai. Ledger: `repo_sync/state/archive_650d.json`.
**503 / 503 archived repos** (350 source + metadata), re-host to 15 GB drives in
progress (`--rehost-mega`); `--verify` har archive ko remote par check karta hai.
Long Windows paths (>260 chars) aur unreadable entries skip hote hain aur count
hote hain — silent fail nahi.

Ledger: `repo_sync/state/clone_650d.json` (per repo phase, root, dir, status —
`scripts/reconcile_clone_650d.py` ise disk ki asli haalat se milata hai, kyunki
kai sessions clone folders move/purge karte rehte hain). Jo repos source tier me
nahi aa sake wo metadata tier me hain — chhupaye nahi gaye, ledger me saaf hain.

## 9. Limitations (honest)

1. **89 rows** ka koi verifiable GitHub upstream nahi — 71 ka repo hi nahi mila,
   18 ka project GitHub par nahi (official home upar table me). Integrate nahi kiya,
   sirf report.
2. **Full source clones 108 GB** hain — local disk par fit nahi; metadata tier
   complete hai, source tier space ke hisaab se.
3. **80 rows `unverified`** — LICENSE file clone me nahi mili ya repo me licence
   file hi nahi; `license_source: none`, guess nahi.
4. Ops deterministic planning/validation/estimation hain — upstream binary nahi
   chalate (ye tier-by-tier design hai, jhoot nahi).
5. **Shared file race**: is workspace me kai sessions/agents ek hi waqt
   `brain/data/empire_specs.json` likhte hain; seeders merge-safe hain (anchor
   rows ka hash compare hota hai), phir bhi backup files banti hain.
