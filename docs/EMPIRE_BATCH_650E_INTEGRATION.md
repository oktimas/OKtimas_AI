# EMPIRE BATCH 650E — agent platforms / demos / data+AI infra (2026-12-10)

Hassan ki **daswin list** (#1–#650) — agent platforms aur browser/desktop agents,
training aur serving, data platforms aur BI, das zubanon ke web frameworks,
databases, search, messaging, Kubernetes aur IaC, identity, security, DFIR,
payments, ERP/CRM, email, telephony, notifications, automation, testing, BaaS,
networking, IoT aur media servers.

Sab kuch **native-offline tier**: OKTIMAS khud planning / validation / estimation
karta hai, upstream ka source code **copy nahi** hota (attribution-only).

---

## 1. Source of truth

| | |
|---|---|
| List file | `brain/data/empire_user_list_650e.txt` — 650 rows, exact, never renumbered |
| Format | `num|owner/repo|flag` — `q` = Hassan ne "check karo" likha |
| Loader | `brain/user_batch_650e.py` |
| List id | `650e` (manifest rows carry it) |

## 2. Resolution honesty (koi slug andaza se nahi)

| outcome | rows | matlab |
|---|---|---|
| `direct` | 48 | jaisa likha tha waisa hi GitHub par mojood |
| `alias` | 338 | likha hua slug 404 tha, asli repo **verify** hua (same owner ya owner-flagship) |
| `none` | **264** | koi verifiable upstream repo nahi — **report kiya, banaya nahi** |

**386 repo rows / 383 unique slugs** (3 rows ek hi repo ko point karte hain:
`keras-nlp-examples` + `keras-hub-models` → `keras-team/keras-hub`,
`Shopify/demo-custom-hydrogen` + `demo-hydrogen-custom` → `shopify/hydrogen-v1`,
`quickwit-oss/demo` + `demo-tantivy` → `quickwit-oss/tantivy`).

In 383 me se **199 slugs pehle ki lists** ke paas already the — dedupe hua, dobara
integrate nahi kiye. **184 naye rows** is batch ne seed kiye.

### Verification chain (evidence files)

1. `scripts/verify_lesson_650e_urls.py` → `brain/data/empire_batch_650e_url_check.json`
   — har slug GitHub API se poocha: **48 ok, 602 not-found, 0 error**.
2. `scripts/resolve_lesson_650e_aliases.py` → pass A (deterministic stem:
   `hashicorp/demo-vault` → `hashicorp/vault`) — **178 resolved**.
3. `scripts/resolve_lesson_650e_aliases_strict.py` — pass B ka strict re-run.
   Pehla search pass cross-owner match bhi le raha tha
   (`Skyvern-AI/workforce` → `Esri/workforce-scripts`) — yeh guess tha, is liye
   **reject** kiya. Strict rule: sirf **same-owner** name match, ya bare
   `<owner>/demo` row ke liye **owner-flagship** (owner ka sab se starred repo,
   ≥200 stars). Nateeja: 116 badle, 44 rahe, **264 drop** → `none`.
   Backup: `brain/data/empire_batch_650e_aliases.pre-strict.json`.

## 3. Domains (57, sirf 1 naya)

Har row apne section ke registered domain me gaya. **Naya vocabulary sirf ek**:

```
search-engine   se_index_plan | se_index_check | se_index_budget | se_query_matrix
```

Baqi 56 domains pehle se `brain/empire_repos.DOMAIN_OPS` me the — reuse, zero
duplicate code. Sab se bari sections: data-platform 24, security-ops 19,
e-commerce 18, identity-access 17, kubernetes 16, dashboard-app 14,
web-framework-misc 14, iac-terraform 12, agent-architecture 10, database 10.

Ops ke naam `se_` prefix ke saath hain kyunki `index_plan` / `index_check` jaisay
naam pehle se doosri batches ke paas hain — `setdefault` ki wajah se silently
unka impl chal jata. Test `test_merged_ops_still_point_at_their_own_impl` isi ko
pakadta hai.

## 4. Files

**Naye**

- `brain/user_batch_650e.py` — loader (rows / resolution / domain / status / tracker tool)
- `brain/lesson_650e_specs.py` — 386 curated (domain, summary)
- `brain/programme_lesson_650e.py` — 383 canonical slugs + SHA-256
- `brain/empire_domains_lesson_650e.py` — naya domain + ops
- `brain/empire_impl_lesson_650e.py` — 4 ops shared engines par
- `brain/empire_<slug>_integration.py` — **184** naye modules
- `tests/test_empire_batch_650e.py` — 23 tests
- `scripts/verify_lesson_650e_urls.py`, `scripts/resolve_lesson_650e_aliases.py`,
  `scripts/resolve_lesson_650e_aliases_strict.py`, `scripts/gen_lesson_650e_specs.py`,
  `scripts/gen_programme_lesson_650e.py`, `scripts/seed_lesson_650e_specs.py`,
  `scripts/build_lesson_650e_integrations.py`, `scripts/clone_batch_650e.py`,
  `scripts/pin_lesson_650e_heads.py`
- `brain/data/empire_user_list_650e.txt`, `empire_batch_650e_url_check.json`,
  `empire_batch_650e_aliases.json`, `empire_batch_650e_heads.json`

**Badle hue**

- `brain/programme_canon.py` — 650e block append
- `brain/empire_repos.py` — domain/op merge (`L650E_DOMAINS_LOADED`)
- `brain/tool_registry.py` — `user_batch_650e` tracker tool
- `brain/data/empire_specs.json` — 5910 → 6094 rows (+184), gap-free numbering
  (backup: `brain/data/empire_specs.bak.650e.json`)

## 5. Licences (GitHub SPDX, evidence-based)

Apache-2.0 139 · MIT 111 · NOASSERTION 76 · BSD-3-Clause 20 · AGPL-3.0 16 ·
GPL-3.0 9 · GPL-2.0 4 · MPL-2.0 2 · MIT-0 / CC-BY-4.0 / ISC / OSL-3.0 / CC0-1.0 /
LGPL-2.1 / EUPL-1.2 / BSD-2-Clause / LGPL-3.0 — 1 each.

Koi upstream code copy nahi hua, is liye copyleft rows (AGPL/GPL/LGPL) bhi
attribution-only hain. Har module ke header me upstream URL + licence likha hai.

## 6. Clones — D: drive par COMPLETE (2026-12-16)

- **383 unique resolved slugs → 382 real git repos on disk, 1 empty upstream.**
- Root: `D:\OKTIMAS_REPOS_650E` (381 valid repos) + `microsoft/magentic-ui`
  pehle se `D:\OKTIMAS_REPOS` me (valid git, skip kiya).
- Strategies (state: `repo_sync/state/clone_650e.json`):
  - **219 shallow** (≤100 MB, depth-1 working tree)
  - **153 metadata** (>100 MB, `--filter=blob:none --no-checkout` — sirf commit+tree
    objects; source on demand: `git -C <dir> checkout -- <path>`)
  - **10 already-cloned** (pichli batches ke roots se reuse)
  - **1 empty-upstream**: `odoo/pos-android-kiosk` — GitHub repo me zero refs,
    clone karne ke liye kuch nahi.
- `odoo/pos-android-kiosk` ke ilawa har repo ka `git rev-parse HEAD` valid hai
  (verify kiya gaya).
- Purane `D:\OKTIMAS_REPOS` ke 68 folders `.git` ke bina bare copies the (29 khali
  shells) — unhe 650E root me proper clone kiya gaya; `scripts/clone_batch_650e.py`
  ab aise no-git folders ko "already on disk" nahi manta.
- Exact HEAD pins pehle se: `brain/data/empire_batch_650e_heads.json` (382/383).
- `scripts/clone_batch_650e.py` resumable hai (`--max-mb`, `--floor-gb`,
  `--workers`, `--limit`), state har 5 repos par save karta hai.

## 7. Evidence

```
python -m unittest tests.test_empire_batch_650e -v     # 23/23 OK
python scripts/gen_lesson_650e_specs.py --check        # clean
python scripts/gen_programme_lesson_650e.py --check    # clean
python scripts/build_lesson_650e_integrations.py --check  # stale 0
user_batch_650e status → 650 rows · 48 direct · 338 alias · 264 none · 383 unique
```

## 8. Known issues (chhupaye nahi)

1. **264 rows ka koi verified upstream nahi** — zyadatar `<owner>/demo-*` guesses
   hain jinka asli repo doosre owner ke paas hai (e.g. `postgres/demo-chinook` →
   asli sample DB `lerocha/chinook-database`). Cross-owner guess na lena hi
   honest rasta tha.
2. **Manifest me pehle se drift hai**: 650d batch ke 353 rows canon order se
   ek position shift hain (unka ek slug `microsoft/vscode-spring-boot-dashboard`
   seed nahi hua). Yeh is batch ne nahi banaya aur is batch ne unhe reorder bhi
   nahi kiya — test sirf apne block ki contiguity + order check karta hai.
3. **Concurrency**: `empire_specs.json` kai sessions likhte hain; is run ke baad
   doosri session ne 27 rows aur add kiye. Seeder merge-safe hai (existing rows
   rewrite nahi hotay).
