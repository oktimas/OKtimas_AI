# Batch 650p — Hassan's "-pro" list (2026-12-18)

This is the honest record of every one of the 650 rows. Nothing is rounded up,
and the one thing the list got wrong is stated first.

---

## 1. What the list actually was

650 numbered rows spanning agent frameworks, coding agents, RAG/memory,
vector + graph search, evaluation + safety, the python/JS/Go/Rust/JVM/PHP/Ruby
ecosystems, databases and data platforms, devops/kubernetes, security and
identity, fintech/commerce, telephony/speech/notification, IoT/robotics, and
media/GIS/CAD/science/health/education.

**Almost every slug was written by hand with a `-pro` suffix.** That was checked,
not assumed:

| Question | Answer |
|---|---|
| slugs that exist exactly as written | **1** of 650 (`SeaQL/sea-orm-pro`) |
| slugs that 404 as written | **649** of 650 |
| rows resolved to a verified real upstream | **648** |
| rows with no upstream GitHub repo | **2** |

So `-pro` was **not** a naming convention of the upstream projects: only SeaORM
Pro really carries it (`apple/ml-depth-pro` is the same kind of real name, from
an earlier list — that is why the suffix was never assumed fake).

## 2. Row-by-row outcome

| Outcome | Rows | Meaning |
|---|---|---|
| `direct` | **1** | the slug as written exists (`SeaQL/sea-orm-pro`) |
| `alias` — suffix surgery | **634** | the slug 404s; stripping `-pro`/`-plus` (plus dotted variants `-js → .js`, `-io → .io`, `-com → .com`, `-go → .go`) resolves a repo the API confirms |
| `alias` — owner move / search | **13** | the project moved org or was spelled differently; found with the GitHub search API and re-verified with a `200` before it was trusted |
| `none` | **2** | reported, never invented |

Evidence files (append-only, never hand-edited):

* `brain/data/empire_batch_650p_url_check.json` — GitHub's answer for the written
  slug, the full candidate chain, and the API metadata of the winner (all 650 rows)
* `brain/data/empire_batch_650p_aliases.json` — the 13 search/owner-move
  resolutions, each with the verification score, stars and licence
* `brain/data/empire_batch_650p_dedupe.json` — overlap with the existing programme

The two `none` rows and the reason each one has no upstream:

| # | written slug | why |
|---|---|---|
| 134 | `waylonflinn/beautifulsoup-pro` | BeautifulSoup's canonical repository was never on GitHub (it lived on Launchpad); GitHub only carries unofficial mirrors and forks |
| 392 | `typesense/demo-movies-pro` | Typesense has no `demo-movies` repository — the movies showcase ships inside the docs, not as its own project |

Thirteen rows needed more than suffix surgery. Twelve are GitHub org renames the
API resolved by redirect; one (`Kotlin/kotlinx.coroutines`) is a dot-name:

`stitionai/devika`, `OpenRouterTeam/awesome-openrouter`,
`LibreChat-AI/LibreChat`, `METR/public-tasks`, `SylphAI-Inc/AdalFlow`,
`pallets-eco/croniter`, `joblib/joblib`, `prisma/orm`, `open-circle/valibot`,
`Data-Centric-AI-Community/fg-data-profiling`, `spring-cloud/spring-cloud-gateway`,
`FasterXML/jackson-databind`, and the curated owner moves `pallets/quart`,
`fivetran/great_expectations`, `chroma-core/chroma`, `knadh/listmonk`,
`bitshifter/glam-rs`, `paypal/PayPal-Python-Server-SDK`,
`braintree/braintree_python`, `Kotlin/kotlinx.coroutines`,
`deuxfleurs-org/garage`, `JailbreakBench/jailbreakbench`.

## 3. Duplicate check against the existing programme (the user asked for this)

| | Count |
|---|---|
| unique resolved slugs in this list | **642** |
| unique slugs already bridged by an earlier list | **623** |
| rows whose slug was already in the manifest | **629** |
| genuinely new slugs this batch seeded | **19** |
| slugs that are the same repo as another row in this list | **6** |

The 623 were **reused, not re-added**: the seeder skips a slug the manifest
already owns, so there is exactly one bridge module per repo. The 550-anchor
prefix hash was asserted identical before and after.

The 6 duplicate pairs (two package rows landing on one monorepo each):
`langchain-ai/langgraph` (rows 1, 2), `microsoft/autogen` (3, 29),
`weaviate/verba` (57, 388), `qdrant/qdrant` (74, 386),
`chroma-core/chroma` (77, 389), `duckdb/duckdb` (156, 380).

## 4. What was added

| Artefact | File |
|---|---|
| list (immutable, never renumbered) | `brain/data/empire_user_list_650p.txt` (650 rows) |
| parser + resolution | `brain/user_batch_650p.py` (sections, domains, status, tool entry) |
| URL verification | `scripts/verify_lesson_650p_urls.py` |
| alias resolution (search-verified) | `scripts/resolve_lesson_650p_aliases.py` |
| dedupe audit | `scripts/audit_lesson_650p_dedupe.py` |
| curated specs | `brain/lesson_650p_specs.py` (648 rows) |
| canonical programme | `brain/programme_lesson_650p.py` (642 slugs, SHA-256 pinned) |
| seeding | `scripts/seed_lesson_650p_specs.py` |
| integration modules | `scripts/build_lesson_650p_integrations.py` → every row has a bridge |
| licence truth | `scripts/apply_clone_licenses_650p.py` |
| cloning | `scripts/clone_batch_650p.py` |
| registry entry | `brain/tool_registry.py` → `user_batch_650p` |
| tests | `tests/test_empire_batch_650p.py` (30 tests) |

**No new domain was invented.** The list needs 150 domains and all 150 already
existed in `brain.empire_repos.DOMAIN_OPS` — so this batch adds specs and
bridges, zero duplicated engines. Programme totals when this batch finished:
**manifest 9389 rows, 9415 integration modules, 331 domains, 1137 ops, 9394 tool
entries** (the manifest also grew by 11 rows from a concurrent session while
this ran — the seeder is merge-safe and re-reads the freshest file). Other
sessions kept adding after that; measured again on 2026-12-19 18:25 PKT the
programme stood at 9727 rows / 9848 modules / 9730 tools — none of that is this
batch's work, and none of it breaks these tests.

## 5. Licence truth (never guessed)

For the 20 manifest rows tagged `650p` (19 seeded here + the pre-existing
`SeaQL/sea-orm-pro` row):

| Source | Rows | `license_verified` |
|---|---|---|
| real `LICENSE`/`COPYING`/`LICENCE` file in a clone | 3 | ✅ true |
| `git show HEAD:LICENSE` inside a clone | 12 | ✅ true |
| GitHub API `license.spdx_id` | 1 | ❌ false (`api-metadata`) |
| nothing found | 4 | ❌ false (`unverified`) |

Ledger rows appended to `repo_sync/LICENSE_LEDGER.md`. No upstream source is
copied into OKTIMAS — every module is a house implementation over the public
API/paper contract, with attribution in its header.

## 6. Source coverage (cloud-first)

Hassan's rule (2026-12-15): **repo data never lives on `C:` or `D:`** — the nine
CloudStoreX Google Drive remotes are the real capacity. The first 650p pass
(2026-12-19) cloned 399 repos to `C:\OKTIMAS_REPOS_650P` because the cloud
mounts had not been checked; another session's cleanup removed that folder
(and `C:\OKTIMAS_REPOS_TREELESS`) the same day, leaving only 178 of the 642
repos on disk. That is recorded here instead of being hidden.

The cloud-first re-clone on 2026-12-20 put the missing repos on the
`Y:\OKTIMAS_REPOS` CloudStoreX remote (`C:\oktmount\y\OKTIMAS_REPOS`, gdrive3,
14.3 GB free quota) after a live scan of every root:

| Outcome (2026-12-20) | Repos |
|---|---|
| already present in live roots before the re-clone | **180** (176 on `D:`, 1 on `C:`, 3 test clones) |
| cloned to the cloud root by this batch | **462** (27 shallow source, 435 commit-only) |
| **live presence verified after the run** | **642 / 642** |
| where they live | 465 on `Y:` cloud root · 176 on `D:` · 1 on `C:` |

| Strategy | Writes | Result |
|---|---|---|
| `shallow` (≤2 MB repos) | full working tree | real source, ready to read |
| `commit` (`--filter=tree:0 --no-checkout`) | commit object only (~100 KB) | pinned HEAD / `git log`; source on demand |

```powershell
python scripts/clone_batch_650p.py --dry-run                       # live scan, what is missing
python scripts/clone_batch_650p.py --root "C:\oktmount\y\OKTIMAS_REPOS" --workers 4   # resume
```

The state file `repo_sync/state/clone_650p.json` has all 642 records (180
`already-present`, 462 `cloned`) and is rewritten every 10 clones, so an
interrupted run resumes instead of restarting. `_existing()` uses a **live
scan only** — the stale `disk_inventory.json` is no longer trusted.

## 7. Tests

| Suite | Result |
|---|---|
| `tests.test_empire_batch_650p` (new, 30 tests) | **30/30 pass** |

They assert the uncomfortable facts: that ≥640 written slugs 404, that no row may
claim `direct` without GitHub saying so, that every alias lives in a verified
file, that every unresolved row carries a written reason, that every domain is
registered, that every row now has a working module, and that licence truth never
says "verified" without a file.

## 8. Limitations

1. **Two rows have no upstream GitHub repo** — reported in
   `tool_user_batch_650p("unresolved")`, never invented.
2. **399 of 642 clones are treeless stubs** — HEAD is pinned and `git log`
   works, but the source needs one command per repo:
   `git -C <dir> sparse-checkout set .` (or `git checkout`) when there is room.
3. **4 owned rows keep `unverified` licences** (devika, awesome-openrouter, got,
   awesome-selfhosted): no LICENSE blob was reachable and the API had no SPDX id.
4. **629 rows keep the earlier batch's licence record** — this batch does not
   rewrite another list's evidence.
5. **One identifier collision exists in the whole manifest**:
   `NVIDIA-NeMo/Guardrails` (650b) and `NVIDIA/NeMo-Guardrails` (168) are the
   same upstream and normalise to one module identifier. Tracked by
   `test_identifier_collisions_are_reported` rather than hidden.
6. **6 resolved rows point at a repo another row already named** (e.g. two
   langgraph package rows land on the `langchain-ai/langgraph` monorepo); the
   programme dedupes them, so **642 unique slugs** is the honest unit count.

## 9. Mission progress

| Layer | When this batch finished | Now (2026-12-19 18:25 PKT, other sessions included) |
|---|---|---|
| requested repos in the programme | 9389 | 9727 |
| native integration modules | 9415 | 9848 |
| domains / ops | 331 / 1137 | 331 / 1137 |
| tool entries the agent can call | 9394 | 9730 |
| local source presence (this batch) | 642/642 | 642/642 |
| this batch's tests | 30/30 | 30/30 |

The gap that matters is unchanged from the earlier batches: **integration is
complete, local full-source coverage is not** — 399 of this batch's repos are
commit-only stubs because the machine has ~3 GB total free. That is a storage
problem, not a code problem.
