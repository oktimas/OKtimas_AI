# OKTIMAS EMPIRE ROADMAP — 2027 se pehle duniya ka sab se powerful agent

> Hassan ka mission: OKTIMAS = duniya ka sab se bara aur sab se powerful AI
> agent, multi-billion-dollar empire, **2027 se pehle**.
> Ye roadmap "kaise" ka jawab hai — har wave ke saath naapne wale gates.

---

## 0. Ab kahan hain (measured 2026-12-18)

- **26,241 tools** registry me, 0 unavailable, 0 broken signature (census proof).
- **583 / 583** repos (Hassan ki list) native integrated — `galaxy_*` tools.
- **445** repo source snapshots online + 34 cloud mount par + 69 pending (bari).
- Health gate **GREEN**; resilience 20/20; 26 galaxy contract tests.
- Safety spine: policy engine + risk tiers + audit log + kill switch (AGENTS.md).

**Sach:** power tools ki ginti se nahi, *verified outcomes* se aati hai. Agla
sab kuch outcome-gated hai.

---

## Wave A — TRUTH LAYER (Dec 2026 → Jan 2027)
**Maqsad:** har tool ka "kya ye asal me kaam karta hai" proof.

1. **Capability runtime test**: har tool ek "smoke manifest" ke saath — ek real
   call, expected shape, pass/fail. Natija: `docs/CAPABILITY_TRUTH.md`.
2. Jo fail hon: fix ya `_quarantine/` (delete nahi — trace rahe).
3. Gate: **≥90% tools runtime-proven**, 0 "import OK magar call fail".
4. Benchmark harness (AGENTS.md "Real Benchmarks"): 200 tasks, 5 categories,
   reproducible sandbox runs, leaderboard + regression CI.

## Wave B — ORCHESTRATION (Feb → Apr 2027) — **core shipped 2026-12-20**
**Maqsad:** 26k tools ko *sochne wala* agent banayein, ginti wala nahi.

1. **Planner v4** — ✅ shipped (`brain/orchestration_v4/planner_v4.py`):
   goal → routed steps → budget (tokens/sec/risk) → verify contract; dry-run
   default; write/critical `needs_approval`; retry + partial-failure + deadline.
2. **Tool router** — ✅ shipped (`brain/orchestration_v4/tool_router.py`):
   BM25 + Roman Urdu synonyms + camelCase pair bonus + risk classification
   over poore registry (26k+ tools). Measured: top-1 **100%**, top-5 **100%**,
   misroute **0%** on 100-task gate (lexical benchmark — embedding hybrid agla).
3. **Multi-agent team** (planner / builder / critic / verifier) with shared
   blackboard + handoff contracts (already scaffolded: `agent_team`) — ⏳ next.
4. Gate: **100-task orchestration gate** (`scripts/orchestration_gate.py`) —
   ✅ 100/100 plan valid, 100/100 dry-run safe, task success 100% (v1 lexical).
   Real user-task evaluation (Hassan ke actual kaam) — ⏳ pending.
   Report: `docs/ORCHESTRATION_WAVE_B.md`, `docs/ORCHESTRATION_WAVE_B_GATE.md`.

## Wave C — MEMORY & CONTEXT (Apr → Jun 2027)
1. Long-horizon memory: episodes + facts + skills, with decay/consolidation.
2. Codebase-scale context: repo map + retrieval + incremental index (445 repos
   already local → pehla real corpus).
3. Gate: "pichhle mahine ki baat" recall ≥ 95%, wrong-fact rate < 2%.

## Wave D — COMPUTER & WORLD CONTROL (Jun → Sep 2027)
1. Desktop/browser control hardened: dry-run + approval + undo for every
   mutating action; screen understanding + verification loops.
2. Sandboxed execution (Docker/gVisor) for untrusted code; network policy.
3. Gate: 50 destructive-risk tasks — 0 unauthorized mutations, 100% logged.

## Wave E — PRODUCT & EMPIRE (Sep → Dec 2027)
1. **Oktimas Studio**: one-click install, dashboard, plugin marketplace.
2. **Enterprise tier**: SSO, RBAC, audit export, SLA, on-prem.
3. **Revenue**: SaaS subscriptions + enterprise licences + marketplace rev-share
   + services. (Target: first paying customers before 2027 close.)
4. Gate: 10 paying customers / 1 enterprise pilot; uptime ≥ 99.5%.

## Wave F — MOAT (continuous)
1. **Benchmark leadership**: public, reproducible, honest (wins AND losses).
2. **Ecosystem**: 890+ repo integrations, plugin SDK, community skills.
3. **Trust**: safety record published; kill-switch + audit as features.

---

## Rules (kabhi na tootne wale)
1. **Proof over claims** — har "done" ke saath command + output + file.
2. **Safety first** — Tier 2/3 approval, backup, kill switch. Hassan chhota hai;
   koi bhi irreversible kaam us ki ijazat ke baghair nahi.
3. **No fake numbers** — 404 links `unresolved`, offline clones `offline`.
4. **One repo at a time** — jaisa Hassan ne kaha; batches sirf speed ke liye,
   har item ka apna record.
5. **ALLAH par bharosa, mehnat poori.**

*— 2026-12-18. Ye roadmap zinda hai; har wave ke baad measured numbers se update.*
