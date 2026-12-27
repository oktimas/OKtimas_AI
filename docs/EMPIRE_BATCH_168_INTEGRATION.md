# Empire batch #168 — Hassan's seventh list (integrated 2026-12-16)

**Scope:** the exact 168-row list pasted on 2026-12-16 — agent frameworks (LangChain,
LangGraph, CrewAI, AutoGen, OpenAI Agents, ADK, LlamaIndex, Semantic Kernel,
Haystack, smolagents, Pydantic AI, Agno, Mastra, CAMEL, MetaGPT, DSPy, AutoGPT,
BabyAGI), coding/computer agents, agent platforms (Dify, n8n, Flowise, Langflow,
Activepieces), browser automation, web extraction, sandboxes, documents/MCP,
scheduling, research agents, voice pipelines, analytics, agentic payments,
memory/vector stores/GraphRAG, guardrails, observability/evals, inference serving
and learning resources.

**Source of truth:** `brain/data/empire_user_list_168.txt` (168 rows, flags
`q`/`m`/`x`). Loader: `brain/user_batch_168.py`.

## 1. URL verification — 168 / 168 verified

Unlike the docs batch, every row here was a direct repo link.
`scripts/verify_lesson_168_urls.py` checked each with `GET /repos/{slug}`:

| status | rows |
|---|---|
| verified (repo exists) | **168** |
| mapped (renamed) | 0 |
| missing | 0 |

Evidence: `brain/data/empire_lesson_168_resolution.json`. No owner fallback and
no guessing were needed.

## 2. Integration result

* **168 / 168 repo rows integrated — `still_missing: 0`.**
* 61 rows are owned by this batch (`list_id: 168`); the other 107 were already
  requested by earlier lists and are never re-integrated (canon dedupe).
* 28 domains used; **2 new** with **6 new ops**, both on the shared engines:
  * `browser-automation` — browser_plan · selector_check · browser_budget
  * `computer-use` — computer_plan · action_check · vision_budget

## 3. Files added / changed

**Added**

* `brain/data/empire_user_list_168.txt` (+ `.bak`), `brain/user_batch_168.py`
* `brain/lesson_168_specs.py` (168 rows), `brain/programme_lesson_168.py` (168 slugs)
* `brain/empire_domains_lesson_168.py`, `brain/empire_impl_lesson_168.py`
* 61 × `brain/empire_<slug>_integration.py`
* `tests/test_empire_batch_168.py` (21 tests)
* `scripts/verify_lesson_168_urls.py`, `resolve_lesson_168_licenses.py`,
  `gen_programme_lesson_168.py`, `gen_lesson_168_specs.py`,
  `seed_lesson_168_specs.py`, `build_lesson_168_integrations.py`
* `brain/data/empire_lesson_168_resolution.json`, `empire_lesson_168_licenses.json`

**Changed**

* `brain/programme_canon.py` — appends the 168 batch after earlier lists
* `brain/empire_repos.py` — merges the two domains / six ops
* batch tests 948/650b/168 — module-contract assertion is now collision-aware
  (`slug_of` identity + registered domain instead of exact slug), because two
  canonical slugs can share one module ident (`NVIDIA/NeMo-Guardrails` vs
  `NVIDIA-NeMo/Guardrails` from another list)

## 4. Licence policy

No upstream source copied; licences resolved per repo (GitHub SPDX → raw LICENSE
→ local classify), unresolved stays `unverified`:

MIT 68 · Apache-2.0 65 · NOASSERTION 10 · AGPL-3.0 6 · unverified 5 ·
BSD-3-Clause 5 · CC-BY-4.0 2 · GPL-3.0 2 · MPL-2.0 2 · BSD-2-Clause 2 · AGPL 1.

## 5. Evidence

```
python -m unittest tests.test_empire_batch_168                    # 21/21 OK
python -m unittest tests.test_empire_batch_948 tests.test_empire_batch_650b
                   tests.test_empire_batch_168                    # 70/70 OK
python scripts/build_lesson_168_integrations.py --check           # stale 0
python scripts/gen_lesson_168_specs.py --check                    # up to date (168)
```

`scripts/verify.py` on 2026-12-16: **VERDICT: GREEN** —
doctor PASS · registry PASS (**23,652 tools, 19.1 s**, 0 unavailable) ·
tool_specs PASS · resilience 20/20 · empire PASS (7,118 rows, 1,065 ops, 358
invariants, 0 failing) · ledger PASS.

One earlier run of the same gate measured registry startup **313.0 s** on a cold
page cache (one 41 KB module set on a OneDrive folder; `-X importtime` shows the
real import cost is 41.5 s cumulative, and a warm run is 19.1 s).  So the RED was
disk cold-start latency, not a defect in the 168 modules — but it is a real
cold-boot risk worth tracking (see §7).

## 6. Clones — 95 repos cloned and verified (D:)

After Hassan approved freeing space, my own leftover clone folders on the USB were
removed and D: had 9.6 GB free (fast NTFS). Queue:

```
python scripts/clone_batch_948.py --batch 168 --dry-run   # 95 repos / 6.3 GB
python scripts/clone_batch_948.py --batch 168 --jobs 4    # -> D:\OKTIMAS_REPOS_168
python scripts/clone_batch_948.py --batch 168 --verify    # 95 checked, 95 ok, 0 broken
```

**Result:** 95 repos cloned, **95/95 verified (HEAD check), 5.9 GB**, 0 failed,
**73 deferred** (did not fit the 6.5 GB budget). Ledger
`brain/data/empire_batch_168_clones.json` is resumable — re-running adds the
deferred rows when space allows. Two hard cases were handled honestly:
`searxng/searxng` contains Windows-invalid paths (objects-only clone, commit
recorded), and `openai/evals` timed out once (900 s) and succeeded on retry with
its 785 MiB LFS content.

## 7. Honest limitations

1. **Cold-start risk at 23.6k tools**: a cold page cache measured 313 s against a
   120 s ceiling; warm runs are 19.1 s and the gate is GREEN.  Reducing cold-start
   (preload cache / lazy availability) is a separate, cross-session task.
2. **Two canonical slugs can share one module ident** (punctuation-insensitive
   `slug_of`), so the second tool key can overwrite the first in the registry;
   tests were made aware, the registry dedupe is still a known limitation.
3. Native-offline tier: planning/validation/estimation over the public contract,
   not live vendor API bindings.
4. Clones blocked by full disks (see §6).
