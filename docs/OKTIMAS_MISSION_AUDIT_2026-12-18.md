# OKTIMAS — Mission Audit & Roadmap (2026-12-18)

> Mission: duniya ka sab se powerful aur sab se bara AI agent; multi-billion-dollar
> empire; 2027 se pehle. Yeh document sach par based hai — jo green hai, jo red
> hai, jo basic hai, aur agla kaam.

## 1. Verified state (measured today)

| Gate | Result | Command |
|---|---|---|
| Health gate | **GREEN** | `python scripts/verify.py --allow-onedrive` |
| Registry | **25,876 tools, 0 unavailable** | verify |
| Tool specs | **0 problems** | verify |
| Resilience | **20/20** | verify |
| Empire programme | **8,996 repos, 1,167 ops, gate GREEN** | verify |
| Commit gate | **OK — 18,230 files (all Python)** | `python scripts/precommit_check.py --all` |
| 905 batch tests (scoped) | **15/15** (1 deselected: global order, external churn) | pytest |
| 905 semantics | **191/191 invariants** | pytest |
| Brain compile | OK (only the intentional `gen_api_unparseable.py` fixture fails) | `compileall` |

## 2. What is actually broken / weak

### 2.1 Global programme consistency is a moving target
Parallel sessions add batches to `brain/programme_canon.py` and seed
`brain/data/empire_specs.json` at different moments. Today the canon briefly held
140 slugs that were not yet seeded, so the global order test was red **for
minutes at a time**. The 905 segment itself is correct:
all 591 slugs are in canon and in the manifest, in the same relative order.
`scripts/repair_manifest_integrity.py` can reorder/renumber once a batch is
settled (dry-run refuses while sets differ).

### 2.2 Semantic invariants cover only 358 / 1,167 ops (~31%)
`tests/test_empire_semantics*` tables exist for the anchor, 221–860, 547 and 905
families. The 760 / 948 / 650e families contribute hundreds of ops without a
value-level invariant, so `scripts/verify.py` prints the warning and
`tests/test_empire_invariants.py` stays red. This is the **single biggest
verification gap**: a tool can regress without any test noticing.

### 2.3 Dead code is huge, but mostly by design
`scripts/dead_code_audit.py` (today): **17,571 modules**, 6,329 production
reachable, 560 test-only, **10,682 unreachable**, of which **9,423 are dynamic
bridges** (safe naming convention, live). Real quarantine candidates: **78**.
`docs/DEAD_CODE_TRIAGE.md` lists 13 `brain` orphans (`agent_loop`,
`benchmarks_engine`, `capability_mode`, `smart_intent`,
`verified_answer_engine`, …) and 122 one-off `tools/*` scripts. Nothing was
deleted in this audit — orphan review needs an owner decision because several
names sound core.

### 2.4 “Power” is still mostly planning, not execution
The 25,876 tools are dominated by native-offline ops (`plan`, `check`, `budget`,
`matrix`, `schema`). They are deterministic and useful, but they do not call the
upstream package or perform the real action. Real execution adapters exist for a
minority (browser, terminal, some SDKs). For a “most powerful agent” claim, the
execution tier is the main capability gap.

### 2.5 Benchmark engine is not yet the Real Benchmarks spec
AGENTS.md defines the Real Benchmarks architecture (sandbox, adapters, grading,
statistics, dashboard). The repo has pieces (`benchmarks/`, `benchmarks_engine`
orphan module) but no end-to-end runner that produces statistically sound,
reproducible comparisons.

### 2.6 Clone store is on volatile removable media
588 / 591 repos were cloned and verified on `F:\OKTIMAS_REPOS_905`. The removable
drive is now unmounted/empty, so those clones are **not currently available**;
the integration modules and manifests are safe in the repo. The three upstream
exceptions remain `prosody/prosody`, `BookedScheduler/booked` (404) and
`graphviz/graphviz` (empty GitHub repo). Re-cloning is blocked until a writable
disk/15 GB drive is mounted again; `scripts/clone_905_nocheckout.py` resumes
exactly from `brain/data/batch_905_clone_coverage.json`.

### 2.7 Heavy test suite can stall
`scripts/run_tests.py` spends minutes scanning installed Windows apps
(Outlook/Codex UWP discovery) before the real assertions. That makes full-suite
runs impractical on this machine and hides regressions behind noise. A fast
“core gate” profile is needed.

## 3. What was fixed in this pass
| Fix | File |
|---|---|
| **Fast core gate** (single pytest invocation, 3.8 min, 26,367 subtests, GREEN) | `scripts/core_gate.py`, `docs/CORE_GATE.json` |
| Manifest integrity tool (park non-canonical rows, reorder to canon, renumber, backup, dry-run) | `scripts/repair_manifest_integrity.py` |
| Clone coverage/verification truth (588/591, paths, unavailable reasons) | `brain/data/batch_905_clone_coverage.json` |
| Clone repair pipeline (tree:0 → blob:none HEAD repair) | `scripts/repair_905_blobnone.py`, `scripts/repair_905_heads.py` |
| URL contract for every generated module | `scripts/fix_integration_urls.py` |
| **Disk rescue**: C: was at 172 MB free and blocked writes; moved disposable caches (`.freebuff`, `temp/archive_650d`) to `D:\_oktimas_archive`, C: back to ~1.3 GB free | — |

Core gate command:

```powershell
python scripts\core_gate.py --json docs\CORE_GATE.json
# GREEN · 9 modules · 113 passed + 26,367 subtests · ~3.8 min
```

The gate deliberately skips the **global programme-order/numbering** tests:
parallel sessions are actively seeding canon (113 slugs mid-flight today), so
those tests flip red for minutes at a time. `verify.py` covers the programme
gate, and the 905 batch keeps its own scoped order assertions.

## 4. Roadmap to the mission (impact-ordered)

### Phase 1 — Truth & reliability (now → 2 weeks)
1. **Invariant coverage to 100%**: one semantics table per batch
   (760, 948, 650e) generated from each domain registry, with a real payload and
   a value-level assertion per op. Gate: `ops_without_invariant == []`.
2. **Fast core gate**: split `scripts/run_tests.py` into `--core` (registry,
   empire, safety, memory, sandbox; target < 3 min) and `--full`. CI uses core.
3. **Programme write lock/merge**: a single seeder process with a file lock so
   canon/manifest can never drift mid-batch; `repair_manifest_integrity.py` runs
   after every batch.
4. **Quarantine review**: decide the 13 `brain` orphans and archive the 122
   one-off `tools/*` scripts with sha256 manifest + one-command restore.

### Phase 2 — Real execution tier (weeks 3–8)
5. **Execution adapters**: for the top 200 repos, add a `real` op that imports
   the package (or calls the binary/API) behind the existing approval tiers.
   Start with the developer stack: git, docker, sqlite/postgres, ffmpeg, qpdf,
   pandoc, playwright, requests/httpx, pandas/numpy.
6. **Sandbox hardening**: every real execution goes through `sandbox_layer`
   with resource limits, network policy and a recorded trace.
7. **Capability truth**: `tool_census` reports `offline` vs `real` per tool;
   the dashboard shows the ratio. Goal: 1,000 real-execution tools.

### Phase 3 — Real Benchmarks (weeks 9–16)
8. Implement the AGENTS.md architecture end-to-end: task library (coding,
   research, agentic, safety), Docker/gVisor runner, adapters, trace DB,
   deterministic graders + calibrated LLM judge, statistics (CI, significance),
   dashboard + PDF/HTML reports, CI regression mode.
9. Publish methodology and a private held-out set; refresh to avoid contamination.

### Phase 4 — Autonomy & scale (weeks 17–30)
10. Multi-agent orchestration with shared task board, budgets and kill switch.
11. Long-horizon memory: profile/episodic/procedural stores with provenance and
    user-visible edit/delete.
12. Self-improvement loop guarded by benchmarks: propose → sandbox → measure →
    promote only on statistically significant gains.

### Phase 5 — Product & empire (weeks 31–52)
13. Desktop/web product polish: onboarding, permissions UX, audit-log viewer,
    one-click reports, plugin marketplace.
14. Reliability SLOs: crash-free sessions, p95 latency, cost per successful task.
15. External proof: public benchmark leaderboard, case studies, partnerships.

## 5. Definition of done for “world’s most powerful” (measurable)
- 100% of declared ops have a value-level invariant and a smoke test.
- ≥ 1,000 tools perform real actions (not only planning), each sandboxed.
- Real Benchmarks: ≥ 500 tasks, ≥ 5 competitor adapters, CI regression alerts,
  published methodology, statistical significance on every claim.
- Safety: 0 critical policy bypasses in the adversarial suite; every action
  audited and reversible where possible.
- Reliability: core gate < 3 min, full suite < 30 min, 0 flaky tests.
- Product: a new user can install, grant scopes, and complete a real multi-step
  task without reading code.

---

*Yeh audit imaandari se likha gaya hai: jo cheez sabit nahi hui, usay “done” nahi
kaha gaya. Agla qadam Phase 1.1 (invariant coverage) hai.*
