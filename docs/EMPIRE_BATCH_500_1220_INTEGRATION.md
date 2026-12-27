# Empire batch 500_1220 — Hassan's 2026-12-20 500-list, integration record

**List:** `brain/data/empire_user_list_500_1220.txt` — 500 rows, exact order,
never renumbered, never edited. SHA-256
`23e1cb07141b03af38e33ebbde66dfae653aee973945d08fb28f27bbfa4ef497`.
Raw URLs: `repo_sync/targets/hassan_500_2026-12-20.txt`.

**Rule:** every row is verified live on GitHub first; rows already owned by an
earlier list are reused, never integrated twice; nothing is silently dropped.
This batch covers **all 500 rows**: 24 reused + 476 new native adapters.

## 1. GitHub audit (live API, 2026-12-20)

| | rows |
|---|---|
| list rows | 500 |
| verified live on GitHub | **500 / 500** |
| missing / not verifiable | 0 |
| archived upstream | 0 |

Evidence: `brain/data/empire_user_list_500_1220_audit.json` (full row metadata:
default branch, size, language, SPDX licence + name, description, topics,
stars), human report `docs/HASSAN_500_2026-12-20_AUDIT.md`.
Script: `scripts/audit_500_1220.py`.

### Licences (GitHub-reported SPDX, all 500)

| licence | rows |
|---|---|
| MIT | 243 |
| Apache-2.0 | 126 |
| NOASSERTION | 51 |
| NONE | 34 |
| AGPL-3.0 | 21 |
| GPL-3.0 | 10 |
| MPL-2.0 | 3 |
| CC0-1.0 | 3 |
| BSD-3-Clause | 3 |
| ISC | 2 |
| CC-BY-4.0 | 2 |
| GPL-2.0 | 1 |
| MulanPSL-2.0 | 1 |

**Policy:** no upstream code is copied or vendored for any repo. AGPL/GPL/MPL
rows are adapter-only (native OKTIMAS ops over the public contract, licence
attribution in the adapter info). NOASSERTION / NONE rows stay `unverified` —
never claimed as a verified permissive licence.

## 2. Reused rows (24 — already owned by earlier lists)

Never re-integrated; their original manifest ownership is preserved.

| list row | repo | earlier list_id | existing domain | licence |
|---|---|---|---|---|
| 32 | `deepsense-ai/ragbits` | 1000 | rag-graph | MIT |
| 36 | `ShengranHu/ADAS` | — | self-improvement | Apache-2.0 |
| 58 | `web-arena-x/webarena` | 650c | benchmark | Apache-2.0 |
| 62 | `edbeeching/godot_rl_agents` | gaps_1189 | rl-environment | unverified |
| 85 | `BAI-LAB/MemoryOS` | — | memory | Apache-2.0 |
| 86 | `kaushikb11/awesome-llm-agents` | 161_852 | agent-workflow | CC0-1.0 |
| 141 | `qdrant/mcp-server-qdrant` | 650b | mcp-server | Apache-2.0 |
| 153 | `Farama-Foundation/ChatArena` | — | agent-society | Apache-2.0 |
| 171 | `robotmcp/ros-mcp-server` | 161_852 | mcp-server | Apache-2.0 |
| 192 | `rive-app/rive-flutter` | 650d | mobile-framework | MIT |
| 231 | `preset-io/agor` | 650b | analytics | unverified |
| 237 | `THUDM/AgentTuning` | — | data-synthesis | unverified |
| 247 | `agent-network-protocol/AgentNetworkProtocol` | 1000 | agent-workflow | Apache-2.0 |
| 277 | `microsoft/TextWorld` | — | rl-environment | MIT |
| 301 | `agi-inc/agent-protocol` | 650e | agent-sdk | unverified |
| 314 | `tsinghua-fib-lab/AgentSociety` | — | agent-society | Apache-2.0 |
| 326 | `e2b-dev/e2b-cookbook` | 650gk | agent-sdk | unverified |
| 427 | `oxwhirl/smac` | — | rl-environment | MIT |
| 435 | `coinbase/agentkit` | 168 | agent-economy | Apache-2.0 |
| 444 | `cloudflare/agents-starter` | 650gk | web-framework | unverified |
| 467 | `Replicable-MARL/MARLlib` | — | rl-environment | MIT |
| 485 | `datalayer/jupyter-mcp-server` | gaps_1189 | mcp-server | unverified |
| 492 | `IAAR-Shanghai/Awesome-AI-Memory` | — | memory | Apache-2.0 |
| 496 | `coleam00/claude-memory-compiler` | 1000 | memory | unverified |

Ledger: `brain/data/empire_batch_500_1220_reused.json`.

## 3. New rows integrated (476)

- Curated specs: `brain/specs_500_1220.py` (`BATCH_SPECS`, keys = Hassan's row
  numbers) backed by `brain/data/empire_batch_500_1220_specs.json`.
  Name, domain and summary come from each repo's own GitHub description +
  topics + language (never invented); script `scripts/gen_specs_500_1220.py`.
- Canon: append-only hook in `brain/programme_extensions.py` adds the batch's
  list slugs from `brain/data/empire_user_list_500_1220.txt`.
- Manifest: seeded by `scripts/seed_batch_specs.py` with `list_id="500_1220"`,
  licence from the live audit, canonical order rebuilt:
  **11,901 manifest rows** (was 11,425 before this batch), canon **12,072**
  slugs (was 11,596), all **500/500** list slugs canonical.
- Modules: provided by the OKTIMAS empire factory (manifest-driven
  `brain/empire_<ident>_integration.py` contract: `is_*_available`,
  `*_get_info`, `*_memory_add`, `*_memory_search`, `*_run`) — 476 new modules,
  no template files copied.
- Registry: `brain/tool_registry.py` auto-registers every manifest row as
  `empire_<ident>`; verified all 476 new tools present with `op` param.

### Domain distribution (476 new)

| domain | count |
|---|---|
| agent-architecture | 152 |
| prompt-optimization | 91 |
| benchmark | 45 |
| rag-graph | 43 |
| agent-society | 30 |
| memory | 29 |
| rl-environment | 13 |
| world-model | 13 |
| model-family | 11 |
| planning | 10 |
| inference-serving | 9 |
| self-improvement | 8 |
| interpretability | 7 |
| post-training-rl | 4 |
| reasoning | 4 |
| data-synthesis | 3 |
| long-context | 2 |
| neuro-symbolic | 1 |
| training-systems | 1 |

### Licence split (476 new)

MIT 236 · Apache-2.0 117 · NOASSERTION 48 · NONE 31 · AGPL-3.0 21 ·
GPL-3.0 10 · MPL-2.0 3 · ISC 2 · BSD-3-Clause 2 · CC0-1.0 2 · CC-BY-4.0 2 ·
GPL-2.0 1 · MulanPSL-2.0 1. Verified licences: 397/476; unverified 79
(NOASSERTION/NONE — reported honestly, adapter-only).

## 4. Tests

`python scripts/run_tests.py tests.test_empire_batch_500_1220` → **16/16 OK**:

* list integrity: 500 rows, numbers 1-500, unique slugs, pinned SHA-256
* every row live-verified on GitHub (branch + API ok)
* coverage honesty: 24 reused rows keep earlier ownership; 476 new rows carry
  `list_id="500_1220"`; all 500 rows accounted for, none dropped/duplicated
* canon membership for all 500 + no duplicate canon slugs + 550 anchor prefix
* module contract for all 476 repos (factory path)
* **every declared op really runs** with realistic inputs — 2,493 ops verified
* memory namespace round-trip
* registry wiring: all 476 `empire_<ident>` tools exist with `op` in params

## 5. Storage (T: 1 TB drive — Hassan's order 2026-12-23)

**Why tarballs:** `git clone`/`git init` cannot run on `T:` (TeraBox
FUSE-rclone mount: `chmod ... config.lock failed`, temp pack files vanish, fresh
files become visible only seconds after close — same reason previous sessions
stored `T:/OKTIMAS_REPOS_500D18` and `T:/OKTIMAS_TARBALLS` as `.tar.gz`). Each
repo is stored as one exact GitHub codeload source archive: complete working
tree, one file per repo.

### Final status (measured 2026-12-24): **500 / 500 stored**

| item | value |
|---|---|
| list rows accounted for | **500 / 500** |
| stored in this batch's store | **499** `.tar.gz` in `T:/OKTIMAS_REPOS_500_1220/` |
| reused pre-existing archive on T: | **1** (`THUDM/AgentTuning` → `T:/OKTIMAS_REPOS/thudm__agenttuning.tar.gz`) |
| failed / missing | **0** |
| size verification | every file checked against the state ledger — 0 mismatches |
| `.part` / partial leftovers | **0** |
| store size | ≈ 11.6 GB compressed source archives |

- Store: `T:/OKTIMAS_REPOS_500_1220/<owner>__<repo>.tar.gz`
- Extraction (when a repo needs real source/build work):
  `tar -xzf "T:\OKTIMAS_REPOS_500_1220\owner__repo.tar.gz" -C <dest>`
- Driver: `scripts/store_500_1220_v2.py` — downloads to a local temp file
  first, then copies to T: and verifies exact size (mount-flap aware, resumable,
  smallest-first, parallel local downloads with serialized T: copies,
  validates gzip header + first tar block). v1 `scripts/store_500_1220.py` is
  superseded (direct-T streaming was fragile on FUSE).
- Supervisor/waiter helpers: `scripts/store_500_1220_loop.py`,
  `scripts/wait_500_1220_done.py` (TeraBox app relaunch + clean resume).
- State: `repo_sync/state/clone_500_1220_state.json` (`stored: 499`,
  `existing: 1`, `failed: 0`)
- Log: `docs/repo_queue_parts/clone_500_1220_2026-12-20.log`
- Note: TeraBox Drive (`terabox-drive.exe`) crashed / mount flapped several
  times during the run; it was relaunched and the driver resumed from the
  ledger until all 500 rows were present and size-verified.

## 6. Limitations (honest)

1. **Integration depth:** these 476 are manifest/factory native adapters —
   OKTIMAS-native domain ops over each repo's contract, registry-discoverable,
   memory-backed. No upstream package is installed or executed; deep per-repo
   bindings (official SDK/CLI wrappers, dependency pins) remain Phase B work for
   the highest-value repos.
2. **Licences:** 79 new rows have unverified licences (NOASSERTION/NONE);
   AGPL/GPL/MPL rows stay adapter-only (no source copied anywhere).
3. **T: storage:** source is stored as tarballs, not `.git` checkouts, because
   the FUSE mount cannot host git metadata. Extract a tarball on an NTFS/local
   path when a repo needs real source inspection or build.
4. **Domain classification:** assigned by an ordered keyword classifier from
   GitHub description/topics/language; a few edge repos may sit in a nearby
   domain (e.g. fintech/trading repos fall under agent-architecture because
   fintech is not an empire domain key).
