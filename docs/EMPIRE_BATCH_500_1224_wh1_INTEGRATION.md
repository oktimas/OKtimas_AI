# Empire batch 500_1224_wh1 — Hassan's 2026-12-24 500-list, integration record

**List:** `brain/data/empire_user_list_500_1224_wh1.txt` — 500 rows, exact order,
never renumbered. SHA-256
`49f23c58dc5602ef23f7106a30728938981b16d35bed40efc18b1df77b806006`.
Raw URLs: `repo_sync/targets/hassan_500_2026-12-24.txt` (paste
`pasted-text-20261224-134706-14a544a9.txt`).

**Rule:** every row is live-verified on GitHub first; rows already owned by an
earlier list are reused, never integrated twice; missing upstream repos are
recorded honestly and never invented.

> **Namespace note (2026-12-25):** several concurrent sessions were given
> different 500-lists on 2026-12-24. The earlier session's paste-1 batch owns
> the `500_1224` namespace (`mindmuxai/brain.md` … `OrgoAI/bops`). This record
> covers the **13:47:06 paste** (`Wh1isper/mcp-email-server` … `HeyPuter/builder`)
> and uses `500_1224_wh1` for its manifest `list_id`, files and storage store so
> the two batches never collide. Paste-1 artifacts were restored byte-exact
> (list SHA `f515faa3…`, 490 rows intact) and its test suite is green.

## 1. GitHub audit (live API, 2026-12-25)

| | rows |
|---|---|
| list rows | 500 |
| verified live on GitHub | **498 / 500** |
| unavailable upstream (404 on API + github.com) | **2** |
| archived upstream | 0 |

Unavailable rows (never integrated, never invented):
- #123 `Alejandros17487/ai-jailbreaks` — HTTP 404
- #286 `makushingu/harness-maxxing` — HTTP 404

Evidence: `brain/data/empire_user_list_500_1224_wh1_audit.json`,
`docs/HASSAN_500_2026-12-24_wh1_AUDIT.md`, script
`scripts/audit_500_1224_wh1.py`.

### Licences (GitHub-reported SPDX, 498 verified rows)

MIT 230 · Apache-2.0 102 · NONE 67 · NOASSERTION 49 · AGPL-3.0 19 ·
GPL-3.0 12 · BSD-3-Clause 5 · MPL-2.0 4 · CC0-1.0 4 · CC-BY-SA-4.0 2 ·
MulanPSL-2.0 1 · GPL-2.0 1 · BSD-2-Clause 1 · MIT-0 1.

**Policy:** no upstream code is copied or vendored. AGPL/GPL/MPL rows are
adapter-only (native OKTIMAS ops over the public contract, attribution in
adapter info). NONE / NOASSERTION rows stay `unverified`.

## 2. Reused rows (6 — already owned by earlier lists)

| list row | repo | existing list_id |
|---|---|---|
| 59 | `MaximeRobeyns/self_improving_coding_agent` | — |
| 110 | `opennars/opennars` | — |
| 133 | `EdanToledo/Stoix` | — |
| 223 | `CraftJarvis/JARVIS-1` | — |
| 361 | `texttron/BrowseComp-Plus` | — |
| 419 | `backnotprop/prompt-tower` | — |

Ledger: `brain/data/empire_batch_500_1224_wh1_reused.json`.

## 3. New rows integrated (492)

- Curated specs: `brain/specs_500_1224_wh1.py` (`BATCH_SPECS`, keys = Hassan's
  row numbers) backed by `brain/data/empire_batch_500_1224_wh1_specs.json`
  (name, domain, summary from each repo's own GitHub description + topics +
  language; never invented). Generator: `scripts/gen_specs_500_1224_wh1.py`.
- Canon: append-only hook in `brain/programme_extensions.py` (list_id
  `500_1224_wh1`).
- Manifest: seeded through `scripts/seed_batch_specs.py` with
  `list_id="500_1224_wh1"` (renamed from the temporary `500_1224` tag after
  the paste-1 reconciliation), licence from the live audit, canonical order
  rebuilt. **492 manifest rows carry `list_id="500_1224_wh1"`**; manifest held
  18,843 rows at seed time.
- Modules: OKTIMAS empire factory synthesizes the native
  `brain/empire_<ident>_integration.py` contract for every manifest row.
- Registry: `brain/tool_registry.py` auto-registers every row as
  `empire_<ident>`; all 492 new tools verified present with `op` param.

### Domain distribution (492 new)

| domain | count |
|---|---|
| agent-architecture | 168 |
| prompt-optimization | 103 |
| rag-graph | 50 |
| benchmark | 43 |
| rl-environment | 31 |
| agent-society | 22 |
| memory | 21 |
| inference-serving | 13 |
| model-family | 9 |
| interpretability | 6 |
| world-model | 6 |
| long-context | 5 |
| self-improvement | 4 |
| planning | 4 |
| post-training-rl | 3 |
| peft-quantization | 2 |
| reasoning | 1 |
| neuro-symbolic | 1 |

### Licence split (492 new)

MIT 227 · Apache-2.0 101 · unverified (NONE) 66 · NOASSERTION 49 ·
AGPL-3.0 18 · GPL-3.0 12 · BSD-3-Clause 5 · MPL-2.0 4 · CC0-1.0 4 ·
CC-BY-SA-4.0 2 · MulanPSL-2.0 1 · GPL-2.0 1 · BSD-2-Clause 1 · MIT-0 1.
Verified licences: **377 / 492**; 115 unverified (reported honestly).

## 4. Tests

`python scripts/run_tests.py tests.test_empire_batch_500_1224_wh1` → **16/16 OK**:

- 500 ordered rows, unique slugs, pinned SHA-256
- GitHub audit evidence: 498 live ok + 2 documented 404 unavailable
- coverage honesty: 492 new (`list_id="500_1224_wh1"`) + 6 reused + 2 unavailable = 500
- canon membership for all integrated slugs + no duplicate canon slugs
- module contract for all 492 new adapters
- every declared op runs with realistic inputs (2,493 ops)
- memory namespace round-trip
- registry wiring (`empire_<ident>` tools with `op` param)

Regression: paste-1 suite `tests.test_empire_batch_500_1224` → 16/16 OK
(restored and namespace-isolated), `tests.test_empire_batch_500_1220` → 16/16 OK.

## 5. Storage on T: (unique namespace `500_1224_wh1`)

`git clone` cannot run on the TeraBox FUSE-rclone mount, so (house pattern) each
repo is stored as one GitHub codeload `.tar.gz`:

- Store: `T:/OKTIMAS_REPOS_500_1224_wh1/<owner>__<repo>.tar.gz`
- Driver: `scripts/store_500_1224_wh1_v2.py` — local temp download → verified
  T: copy; parallel local downloads, serialized T: copies; mount-flap aware;
  resumable; links archives already present in other T: stores; 2 upstream-404
  rows recorded `unavailable`.
- State: `repo_sync/state/clone_500_1224_wh1_state.json`
- Log: `docs/repo_queue_parts/clone_500_1224_wh1_2026-12-25.log`
- Verification: `python scripts/store_500_1224_wh1_v2.py --verify`

Storage progress/final counts are recorded in the state file (updated after the
run completes).

## 6. Limitations (honest)

1. **Integration depth:** manifest/factory native adapters — OKTIMAS-native
   domain ops over each repo's contract, registry-discoverable, memory-backed.
   No upstream package is installed or executed; deep per-repo bindings remain
   Phase B work for high-value repos.
2. **2 rows do not exist upstream** (404) — not integrated, listed above.
3. **115 new rows have unverified licences** (NONE/NOASSERTION); AGPL/GPL/MPL
   rows are adapter-only, no source copied anywhere.
4. **T: storage is tarballs, not `.git` checkouts** (FUSE mount cannot host git
   metadata). Extract on local NTFS when real source/build work is needed:
   `tar -xzf "T:\OKTIMAS_REPOS_500_1224_wh1\owner__repo.tar.gz" -C <dest>`.
5. **Domain classification** is an ordered keyword classifier over GitHub
   description/topics/language; some edge repos sit in a nearby domain.
6. Concurrent sessions shared the `500_1224` date tag; this batch uses the
   `500_1224_wh1` namespace to stay isolated (no manifest/file/storage clash).
