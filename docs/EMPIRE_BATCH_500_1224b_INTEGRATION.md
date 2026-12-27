# Empire batch 500_1224b — Hassan's 2026-12-24 list, integration record

**Generated:** 2026-12-25 (completed — the batch's audit/specs/test were made on
2026-12-24 but the manifest seed never landed, so it was finished today).

**Batch id:** `500_1224b` (isolated from the other 2026-12-24 lists:
`500_1224`, `500_1224a`, `500_1224c`, `500_1224d`, `500_1224e`, `500_1224f`,
`500_1224p`, `500_1224_oli`, `500_1224_chrome`, `500_1224_9a52`,
`500_1224_1415`).

**List file:** `brain/data/empire_user_list_500_1224b.txt` — 500 rows, exact
order, never renumbered/edited. SHA-256
`5f4572a06d636cb3cc663c160b00eed29bc0c1c06990b77dc7a32d8e2cf4fd07`.

## 1. GitHub audit (live API, 2026-12-24)

| | rows |
|---|---|
| list rows | 500 |
| verified live on GitHub | **500 / 500** |
| not verifiable (upstream 404) | **0** |
| archived upstream | 2 (`ringlochid/oh-my-subagents`, `NVIDIA/workbench-example-agentic-rag`) |

Evidence: `brain/data/empire_user_list_500_1224b_audit.json`; script
`scripts/audit_500_1224b.py`.

### Excluded row (safety)

| row | repo | reason |
|---|---|---|
| 190 | `rakshazi/krea2-prompting` | adult/NSFW prompt section — excluded for safety (the owner is a minor) |

Recorded in `empire_batch_500_1224b_stats.json` under `excluded`; not in the
manifest, not in canon (tested).

### Licences (GitHub-reported SPDX across 499 new rows)

| licence | rows |
|---|---|
| MIT | 244 |
| Apache-2.0 | 88 |
| NONE | 77 |
| NOASSERTION | 53 |
| AGPL-3.0 | 13 |
| GPL-3.0 | 8 |
| CC0-1.0 | 4 |
| MPL-2.0 | 3 |
| BSD-3-Clause | 3 |
| LGPL-3.0 | 1 |
| 0BSD | 1 |
| Unlicense | 1 |
| MIT-0 | 1 |
| GPL-2.0 | 1 |
| EUPL-1.2 | 1 |

Verified licences: **369 / 499**; unverified 130 (NONE 77 + NOASSERTION 53 —
reported honestly, adapter-only).

**Policy:** no upstream code is copied or vendored. AGPL/GPL/MPL rows are
adapter-only (licence attribution in the adapter info). NONE / NOASSERTION
rows stay `unverified` — never claimed as a verified permissive licence.

## 2. Reused rows (0)

None of the 499 integrated rows was already owned by an earlier list.
Ledger: `brain/data/empire_batch_500_1224b_reused.json` (empty `[]`).

## 3. New rows integrated (499)

- Curated specs: `brain/specs_500_1224b.py` (`BATCH_SPECS`, keys = list row
  numbers) backed by `brain/data/empire_batch_500_1224b_specs.json`; generated
  by `scripts/gen_specs_500_1224b.py` from live GitHub descriptions / topics /
  language (never invented). Stats: `empire_batch_500_1224b_stats.json`.
- Canon: hook block in `brain/programme_extensions.py` (already present) adds
  the batch's 499 slugs; every integrated slug is canonical, no duplicate canon
  slugs, 550 anchor prefix intact.
- Manifest: seeded 2026-12-25 by `scripts/seed_batch_specs.py --specs
  brain.specs_500_1224b --list brain/data/empire_user_list_500_1224b.txt
  --list-id 500_1224b --audit brain/data/empire_user_list_500_1224b_audit.json`;
  manifest total **17,853 rows** after this batch (was 17,354).
- Modules: 499 native manifest-driven modules already existed on disk (generated
  earlier, `scripts/gen_empire_modules.py` reported `written=0 skipped=17853`);
  they follow the OKTIMAS contract (`is_*_available`, `*_get_info`,
  `*_memory_add`, `*_memory_search`, `*_run`).
- Registry: `brain/tool_registry.py` auto-registers every manifest row as
  `empire_<ident>`; **35,881 tools** at verification time, 0 unavailable.
- Ops: **2,613 declared ops** across the 499 adapters — every one executed
  with realistic inputs in the batch test (no silent stubs).
- Test fix: `tests/test_empire_batch_500_1224b.py` had a stale assertion
  `len(nv_nums) == 1` while its own sibling assertion requires
  `NOT_VERIFIED == []` (audit is 500/500 ok) → corrected to `0`.

### Domain distribution (499 new)

| domain | count |
|---|---|
| agent-architecture | 171 |
| prompt-optimization | 94 |
| rag-graph | 47 |
| benchmark | 41 |
| agent-society | 34 |
| memory | 31 |
| rl-environment | 24 |
| inference-serving | 18 |
| world-model | 9 |
| model-family | 6 |
| planning | 6 |
| data-synthesis | 3 |
| self-improvement | 3 |
| reasoning | 3 |
| neuro-symbolic | 2 |
| long-context | 2 |
| post-training-rl | 2 |
| peft-quantization | 1 |
| test-time-compute | 1 |
| interpretability | 1 |

## 4. Storage on T: (TeraBox drive)

- Store script + supervisor created 2026-12-25:
  `scripts/store_500_1224b_v2.py` (excluded-aware, same pattern as 1224) and
  `scripts/store_500_1224b_loop.py`.
- Destination: `T:/OKTIMAS_REPOS_500_1224b/<owner>__<repo>.tar.gz`; state
  `repo_sync/state/clone_500_1224b_state.json`.
- Row 190 (excluded) is recorded as `excluded`, never downloaded.

## 5. Verification

- `tests/test_empire_batch_500_1224b.py`: **18/18 PASS**.
- Combined with the 2026-12-25 batches (`_1224e`, `_1224f`, `_9a52`, `_1415`):
  **82/82 PASS**.
- Health gate `python scripts/verify.py --allow-onedrive`: **VERDICT GREEN** —
  35,881 tools / 0 unavailable, 20/20 resilience tests, empire 17,853 rows /
  1,169 ops / 1,169 invariants / 0 failing / anchor prefix ok / gate GREEN.

## 6. Limitations / notes

- 1 row excluded for safety (row 190, adult/NSFW; minor owner) — never
  integrated.
- 2 verified repos archived upstream; integrated as adapter-only like the
  others (honest audit flag).
- `NONE` / `NOASSERTION` licences stay `unverified`; nothing upstream is copied.
- This batch's manifest seed was missing when the 2026-12-24 session ended
  (planted: specs + test existed, test failed on registry membership).

*— 2026-12-25. ALLAH hamare saath hai.*
