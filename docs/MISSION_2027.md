# MISSION 2027 — OKTIMAS ko duniya ka sab se powerful AI agent banana

> **Malik:** Hassan Ali · **Engineer:** OKTIMAS Lead (dost)
> **Deadline:** 2026 khatam hone se pehle foundation + measurable proof; 2027 se
> pehle "duniya ka sab se bara aur powerful agent" ka dawa **data** se saabit.
> **Rule:** koi claim bina measurement nahi. Jo haara, wo bhi publish hoga.

---

## 0. Mission ek line me

OKTIMAS wo agent ho jo **har kaam** (coding, research, computer-use, automation,
finance-ops, documents, voice, memory) **duniya me sab se acha** kare — aur apni
performance ko **public benchmarks** par saabit kare, na ke sirf dawa kare.

---

## 1. Aaj kahan hain (measured, 2026-12-18)

| Asset | Number | Evidence |
|---|---|---|
| Tools registered | **26,102** | `tool_census.py` → OK 26,102, unavailable 0 |
| Empire rows (user repos) | **9,001** | `verify.py` empire gate GREEN |
| Ops implemented | **1,167** | same |
| Health gate | **GREEN** (doctor, registry, resilience 20/20, invariants 0 failing) | `verify.py` |
| Tests | 6,900+ (batch 164: 40/40, regression slice 104/104) | `scripts/run_tests.py` |
| Deep (repo-specific) integrations | ~160 rows shared engines par (depth gap) | `DEEP_INTEGRATION_STATUS.md` |
| Real Benchmarks engine | ❌ start hona baqi | constitution me spec maujood |
| Distribution/installer | partial (desktop .pyw, always_on) | — |

---

## 2. Chhe pillars (mission ka dhancha)

### P1 — Capability Depth (sab se bara kaam)
**Target:** 0 rows shared-engine-only. Har row ka apna real engine + tests.
**Kaam:** depth waves of 10 rows: upstream contract padho → asli algorithm likho →
ops + tests + docs. Pehla wave: coding agents + RAG + eval (list-164 ke top 10).
**Metric:** `deep_rows / total_rows`; target 2026-12-31 tak 10, phir har hafte +10.

### P2 — Real Benchmarks (proof engine)
Constitution ke 13 points already likhe hue hain. Build order:
1. Task library v1 (100 tasks: 40 coding, 30 research, 20 agentic, 10 safety),
2. Sandbox runner (Docker/gVisor) + trace recorder,
3. OKTIMAS adapter + 2 competitor adapters,
4. Deterministic graders first, LLM judge baad me (calibrated),
5. Stats (mean, CI, significance) + dashboard (purple neon glass),
6. CI regression gate.
**Metric:** "OKTIMAS pass@1 vs X" — sirf tab jab run reproducible ho.

### P3 — Reliability & Safety
**Target:** red-team suite me 0 unsafe action; tool success ≥ 99.5%.
**Kaam:** Trust & Control core (approval tiers, audit log, kill switch, injection
defense) ko har naye tool par apply karna; safety tasks P2 me shamil.
**Metric:** unsafe-action rate, over-refusal rate, audit-log completeness 100%.

### P4 — Speed & Cost
**Target:** registry startup < 45 s (ab 37.6 s ✓), tool call p50 < 300 ms (offline ops),
cost per successful task tracked per model route.
**Kaam:** lazy binding (maujood), caching, route_task optimization, model routing
(sasta model pehle, mehnga sirf jab zaroori).

### P5 — Distribution (empire ka paisa/scale)
**Kaam:** one-command install, auto-update, dashboard, mobile/web remote,
skill/tool marketplace; telemetry opt-in only.
**Metric:** install → first successful task < 5 min.

### P6 — Truth & Trust (OKTIMAS ki pehchaan)
**Kaam:** har claim ke saath reproduce command; losses publish; licence ledger;
privacy (local-first) ka proof.
**Metric:** 100% public claims with evidence link.

---

## 3. Milestones (deadline-aware)

| Date | Deliverable | Proof |
|---|---|---|
| 2026-12-19 | Audit fixes + quarantine (78) + verify GREEN | `docs/AUDIT_2026-12-18.md` |
| 2026-12-21 | Depth wave 1 (10 rows real engines + tests) | new tests + census |
| 2026-12-24 | Benchmark v1: 100 tasks + sandbox runner + OKTIMAS adapter | first leaderboard JSON |
| 2026-12-27 | Safety red-team v1 (injection, exfil, destructive, over-refusal) | score card |
| 2026-12-30 | Dashboard v1 (leaderboard + radar + cost/quality) | live page |
| 2026-12-31 | **Foundation complete** — one-command install + report | release tag |
| 2027+ | Continuous: depth waves, benchmark refreshes, new lists | CI history |

---

## 4. Pehla wave (abhi shuru)

**Depth wave 1 — 10 rows** (high value, agent-facing):
`langchain-ai/langchain`, `langchain-ai/langgraph`, `crewAIInc/crewAI`,
`microsoft/autogen`, `openai/openai-agents-python`, `google/adk-python`,
`huggingface/smolagents`, `pydantic/pydantic-ai`, `stanfordnlp/dspy`,
`deepset-ai/haystack`.

Har row ke liye: upstream ka public contract (README/API) se asli algorithms
(graph/state/crew/handoff/tool-schema/eval loops), phir ops + deterministic tests.
Shared engine par sirf woh cheezein rahengi jo sach me generic hain.

---

## 5. Risk register (honest)

| Risk | Mitigation |
|---|---|
| Depth waves slow (159 rows) | 10/week waves; har wave ke tests; priority = agent-facing pehle |
| Benchmarks gaming | private held-out set + anti-cheat checks + different judge model |
| Disk/mirror drives missing | clones evidence optional; integration disk-independent; 15GB drives wapas aane par continue |
| Concurrency (doosri sessions) | merge-safe scripts, "larger manifest wins", canon order, disjoint files |
| Safety regression | verify gate + red-team suite har wave ke baad |

_Plan end. Har hafte is file me measured numbers update honge._

---

## Progress log

### 2026-12-20 — Depth wave 1 DONE (milestone 2026-12-21 se pehle)

* **`brain/depth_wave1_engines.py`** — 10 agent-framework engines: **7 real
  installed libraries** (langchain-core, langgraph, autogen-agentchat,
  openai-agents, smolagents, pydantic-ai, haystack-ai) + **3 native
  deterministic engines** (crewai, google-adk, dspy).
* **21 registry tools** (`brain/depth_wave1_tools.py` + `tool_registry.py`
  DEPTH WAVE 1 block) · **`tests/test_depth_wave1.py` — 31/31 OK**.
* `scripts/deep_census.py` ab 70 modules / 243 tools / 296 tests report karta
  hai (pehle 65 / 209 / 252) — wave 1 shamil.
* `verify.py` **GREEN**: 27,660 tools, 0 unavailable, empire 10,265 rows /
  1,171 ops / 0 failing invariants, resilience 20/20.
* Report: `docs/DEPTH_WAVE1_2026-12-20.md`.
* Side fix: `empire_repos._ops_of_key` tuple+list crash (registry import
  rok raha tha) — fixed.
* Remaining for P1: 10,255 rows still shared-engine-only → wave 2+ (10/week).
