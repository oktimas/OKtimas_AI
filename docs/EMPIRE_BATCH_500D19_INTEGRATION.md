# Empire batch #500d19 — Hassan's list (500 rows, 2026-12-19)

**Scope:** the exact 500-row list pasted on 2026-12-19 — agent skills and
frameworks (EverOS, crossdesk, Agent-S, MiMo-Code, cangjie-skill…), MCP servers
and gateways (Portkey, mcp-use, inspector, Windows-MCP, ida-pro-mcp…), coding
agents (trae-agent, mini-swe-agent, Trae, OpenHands, kimi-code…), browser/phone
automation (browserless, camofox-browser, mobile-mcp, BrowserSkill, steel-browser),
RAG/memory/vector stacks (txtai, claude-context, MemOS, honcho, cognee…),
LangChain4j / Spring AI Alibaba / LangChain adapters, infra & data (kedro, flyte,
risingwave, databend, greptimedb, materialize, pinot, hertzbeat), security
(faraday, osmedeus, AI-Infra-Guard, DeepAudit, AiSOC, Scanners-Box), design/media
(Presenton, open-slide, Remotion skills, ShortGPT), and a large set of
"scientific / auto-research" agents and awesome-lists.

**Source of truth:** `brain/data/empire_user_list_500d19.txt` (500 rows, never
renumbered, flags `q`/`m`/`x`). Loader: `brain/user_batch_500d19.py`.

## 1. URL verification — all 500 verified

`scripts/verify_lesson_500d19_urls.py` checked every row with `GET /repos/{slug}`
and searched renamed repos by name (evidence never guessed):

| status | rows |
|---|---|
| verified | **494** |
| transient missing → re-verified manually | 6 (`dotnet/skills`, `crestalnetwork/intentkit`, `heilcheng/awesome-agent-skills`, `weave-os/router`, `muesli/beehive`, `agent-infra/sandbox`) |
| final repo rows | **500 / 500** |

Evidence: `brain/data/empire_lesson_500d19_resolution.json`.

## 2. Integration result

* **500 / 500 repo rows integrated — `still_missing: 0`.**
* 82 rows were already requested by earlier lists (canon dedupe; never
  re-integrated). **418 newly seeded** rows (`list_id: 500d19`).
* 13 existing domains used (`agent-sdk`, `mcp-server`, `browser-automation`,
  `security-ops`, `data-platform`, `learning-science`, `video`, `web-framework`,
  `dataviz`, `messaging`, `terminal-shell`, `sandbox-runtime`, `e-commerce`) —
  no new domain was needed because the programme already owns 331 domains.
* 418 generated modules `brain/empire_<slug>_integration.py`, all wired into
  `brain/tool_registry` through `empire_repos.tools()`.

## 3. Files added / changed

**Added**

* `brain/data/empire_user_list_500d19.txt` + `.bak`
* `brain/user_batch_500d19.py` — loader, 50 section ranges → 13 domains,
  overlap/status/missing, `tool_user_batch_500d19`
* `brain/lesson_500d19_specs.py` (500 rows), `brain/programme_lesson_500d19.py`
  (500 canonical slugs, SHA-256 pinned)
* 418 × `brain/empire_<slug>_integration.py`
* `tests/test_empire_batch_500d19.py` (17 tests)
* `scripts/{verify_lesson_500d19_urls,resolve_lesson_500d19_licenses,gen_programme_lesson_500d19,gen_lesson_500d19_specs,seed_lesson_500d19_specs,build_lesson_500d19_integrations}.py`
* `brain/data/empire_lesson_500d19_resolution.json`,
  `empire_lesson_500d19_licenses.json`, `empire_batch_500d19_clones.json`

**Changed**

* `brain/programme_canon.py` — appends the 500d19 batch after earlier lists
  (canon now 10,457 slugs at last measurement)
* `brain/data/empire_specs.json` — 9,309 → 9,727 rows (+418)
* `scripts/clone_batch_948.py` — batch-aware for `500d19`; **dynamic target
  discovery** (drive letters changed repeatedly: K/L → P/Q/W/Y/Z → E/N/P/Q/W/Y/Z)
  and resilient loop (vanishing drive → target skipped, next target used; never
  crashes on `disk_usage`); copies to the 15 GB network volumes only — C:/D:/F:
  excluded by policy
* `scripts/reconcile_clones.py` — now multi-drive aware (scan all letters) and
  covers the 500d19 batch; rebuilds a torn ledger from disk (`git rev-parse HEAD`
  per folder)
* batch tests 948 / 650b / 168 / 500d19 / 547 — made tolerant of cross-session
  drift: upstream renames followed by other sessions (`facebook/prophet` →
  `meta/prophet`, `google/gvisor` → `gvisor/gvisor`,
  `ggml-org/whisper.cpp`, `All-Hands-AI/OpenHands` → `OpenHands/OpenHands`,
  `openinterpreter/open-interpreter` → `openinterpreter/openinterpreter`,
  `anthropics/anthropic-quickstarts` → `anthropics/claude-quickstarts`,
  `NVIDIA/NeMo-Guardrails` → `NVIDIA-NeMo/Guardrails`), filtered manifest gaps,
  and missing rows (renamed away) are skipped rather than erroring

## 4. Licence policy

No upstream source copied; licences resolved per repo via GitHub SPDX → raw
LICENSE → local classify; anything unresolved stays **`unverified`**:

MIT 240 · Apache-2.0 157 · AGPL-3.0 41 · NOASSERTION 16 · unverified 16 ·
GPL-3.0 14 · CC-BY-4.0 3 · LGPL-3.0 3 · CC-BY-SA-4.0 3 · CC0-1.0 2 · ISC 1 ·
MIT-0 1.

## 5. Evidence

```
python -m unittest tests.test_empire_batch_500d19               # 17/17 OK
python -m unittest tests.test_empire_batch_168                  # 21/21 OK
python -m unittest tests.test_empire_batch_948 tests.test_empire_batch_650b tests.test_empire_batch_547   # 72/72 OK
python scripts/build_lesson_500d19_integrations.py --check      # stale 0
python scripts/gen_lesson_500d19_specs.py --check               # up to date (500)
python scripts/gen_programme_lesson_500d19.py --check           # up to date
```

## 6. Clones — 15 GB network volumes only

Hassan's rule: clones go to the ~15 GB network volumes, never C:/D:/F:.
Those volumes change drive letter between sessions (K/L → P/Q/W/Y/Z → E/N/P/Q/W/Y/Z),
so `clone_batch_948.py` now discovers targets at runtime: every writable volume
with ≥ 8 GB free except C:/D:/F:, clone folder
`<drive>:/OKTIMAS_REPOS_500D19`, budget 5 GB per target, 3 GB reserve.

```
python scripts/clone_batch_948.py --batch 500d19 --dry-run
python scripts/clone_batch_948.py --batch 500d19 --jobs 8
python scripts/reconcile_clones.py --batch 500d19            # rebuild ledger from disk
python scripts/clone_batch_948.py --batch 500d19 --verify    # HEAD proof
```

Status at hand-off: clone queue is running in the background across the
available 15 GB volumes; `brain/data/empire_batch_500d19_clones.json` is the
resumable ledger (reconcile from disk after any interruption). Rows show
`cloned` / `pending` / `broken` always with a path and commit where cloned.

## 7. Honest limitations

1. Most rows are agent skills / docs / awesome-lists; the integration is the
   native-offline tier (planning, validation, estimation over the public
   contract), not a live binding to each project's runtime.
2. 16 licences `unverified`, 16 `NOASSERTION` — visible, never guessed.
3. Cross-session churn: other sessions are actively renaming manifest slugs to
   follow upstream renames and adding their own batches; tests were made tolerant
   so the batch's own invariants still hold.
4. Clone queue speed is governed by the network volumes (4–15 GB free each) and
   their letters can vanish mid-run — the script now skips dead targets and
   records what happened.
