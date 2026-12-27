# OKTIMAS — AAGE KA ROADMAP

> Date: 2026-11-22. Base: live status (Wave-359) + `docs/MISSION_100_POST_REPO.md`.
> Principle: pehle repo era close → phir brain core → phir pillars → phir paisa.
> Koi time pressure nahi; tarteeb ahem hai. Har phase ke baad verify chain green hona zaroori.

---

## AB KI POSITION (starting line)

- Parts A–L: **CLOSED** (12 parts).
- Part M: **84/153** — 69 rows baqi.
- Registry 12,870 tools · matrix 894 · golden 8,512 · gate PASS · audit 9/9 · scorecard 100.0.
- Worker live hai (~10 waves/din, 3–4 repos per wave).

---

## PHASE PLAN (honest timeline)

### PHASE 0 — REPO ERA FINISH (abhi → ~3–4 din)
- 69 rows ÷ 3.5 rows/wave ≈ **18 waves** ≈ **1.5–2 din** (worker live pace).
- **M101–M106** (#85–#98 electrical/EDA/SPICE), **M107–M117** (#99–#109 drones/photogrammetry),
  **M118–M132** (#110–#124 geospatial), **M133–M140** (#125–#132 energy sim),
  **M141–M149** (#133–#141 stats/measurement), **M150–M153 close** (#142–#153 agents/MCP dedupe/audit).
- Part M close pe: MISSION checkpoint #1 (registry freeze candidate, totals reconcile).
- **Parallel boss work:** C: disk cleanup approval, Mega re-auth, mega backup heal.

### PHASE 1 — REPO ERA CLOSE / CONSOLIDATION (~12–18 din) [Mission #2–#6]
1. Post-queue audit 10% (3–5d) — module load, tests, route, license note; fake/partial → fix ya LIMIT.
2. Capability consolidation (5–7d) — duplicate layers merge (vector DBs ek router ke peeche), naming clean, dead entries out.
3. Registry freeze v1 (2d) — snapshot, categories, per-pillar counts, CAPABILITIES.md freeze.
4. License/compliance pack (2d) — repo→license→mode table; AGPL/fair-code "no code copy" list; NOASSERTION manual verify.
5. Docs refresh (2d) — ARCHITECTURE/README/CAPABILITIES/tracker totals sync.
- **Milestone M1:** "Repo Era Closed" — registry frozen, compliance pack signed, docs truth.

### PHASE 2 — BRAIN CORE (~35–50 din) [Mission #7–#18]
Router v3 → local tier → memory v2 → knowledge graph → RAG v2 → tool schema → planner v3 → reflection → guardrails v2 → observability → prompt library → skills v2.
- **Milestone M2:** "Brain v2" — router cost/quality routing live, KG recall working, traces local, guardrails enforce.
- GPU na ho to: local tier 8B quantized tak; 30B+ gate pe.

### PHASE 3 — PERCEPTION & CONTROL (~30–48 din) [Mission #19–#30]
Screen v2, browser safety, desktop safety, docs intelligence, vision v2, voice out/in, watch mode, notifications, email/calendar read-only, remote (SIM gate), mobile PWA.
- **Milestone M3:** "Eyes/Hands v2" — 0-LLM first pass, dangerous-action gates, human-in-loop login/payment.
- Human: mic permission, SIM (remote item blocked).

### PHASE 4 — PRODUCT SURFACE (~25–36 din) [Mission #31–#40]
Desktop app v2, palette, secrets UI (masked last-4), health dashboard, auto-update, installer, plugin SDK, scopes, bilingual UX, crash reporting.
- **Milestone M4:** "Product v2" — daily-driver app, one-click install, health at a glance.

### PHASE 5 — EVAL & RELIABILITY (~20–34 din) [Mission #41–#50]
Flake hunt, eval harness, per-pillar regression, failure injection, 7-day soak, perf budgets, security scan, backup/restore drill, DR runbook, incident playbook.
- **Milestone M5:** "Reliability Certified (internal)" — soak clean, restore proven, runbooks ready.

### PHASE 6 — PILLARS (parallel, ~40–60 din wall-clock) [Mission #51–#86]
- YouTube (51–58): content factory → publish (keys needed) → analytics loop.
- Ecommerce (59–68): Shopify/Amazon ops → pricing/inventory → support/ads gated.
- Social (69–76): scheduling → engagement inbox → cross-posting.
- Trading (77–86): data → backtest → risk → **paper 30-din** → live sirf human approve.
- **Milestone M6:** "Pillar Proofs" — har pillar ka minimal E2E + analytics scorecard.

### PHASE 7 — MONEY OPS & SCALE (~45–60 din + revenue cycle) [Mission #87–#100]
Invoicing/accounting/tax calculators, payments read-first, P&L reporting, GPU/cloud decisions, multi-agent workforce, security/legal review, first $1, 30-day autonomous trial, certification, expansion playbook, checkpoint + next 100.
- **Milestone M7:** "First Revenue" — ek pillar pe pehla $1 (market-dependent 30–90 din).
- **Milestone M8:** "Mission Checkpoint" — re-baseline + next 100 plan.

### TOTAL
- Repo era: **~3–4 din** (M baqi) + **~2 hafte** close/consolidation.
- Brain → product → eval: **~4–5 mahine** (sequential).
- Pillars + money: **~2 mahine** (parallel) + revenue cycle.
- **Realistic mission checkpoint: 6–9 mahine** — human blockers jitni jaldi clear, utna tez.

---

## AGLA 7 DIN (concrete)

| Din | Worker | Boss |
|---|---|---|
| 1 | W360–W364: M #85–#98 (electrical/SPICE) | Disk cleanup approval; C: 1.4 GB → 15 GB+ |
| 2 | W365–W369: M #99–#109 (drones/photogrammetry) | Mega re-auth; backup heal plan |
| 3 | W370–W374: M #110–#121 (geospatial) | I1 integrity check PR review |
| 4 | W375–W378: M #122–#132 (energy sim) | I2 versioned backup setup |
| 5 | W379–W382: M #133–#141 (stats/measure) | 10% audit sample prepare |
| 6 | W383–W386: M #142–#153 (agents/MCP dedupe) + **PART M CLOSE** | Full verify chain + freeze v1 draft |
| 7 | Phase 1 start: post-queue audit | Compliance pack skeleton |

> Worker pace assumption: ~10 waves/din. Agar slow ho to timeline stretch — **koi fake success nahi**.

---

## RISK REGISTER (top)

| Risk | Impact | Mitigation |
|---|---|---|
| **C: 99% full (1.4 GB)** | Disk-level corruption dobara (Nov-19 jaisa) | Cleanup approval; temp/logs prune; move artifacts D:; integrity check |
| Mega backup poisoned | Corrupted copies restore ho sakti hain | `rclone sync --backup-dir`; heal; restore drill (#48) |
| OneDrive 27 placeholders | tools/lib modules degraded | OneDrive repair ya local copies |
| RAM 0.6–0.8 GB free | New spawns pause | Browser/editor discipline; upgrade RAM later |
| GPU missing | 30B+ local, heavy vision/training blocked | Cloud GPU credits (human) |
| Keys missing | YouTube/Shopify/Amazon/payments blocked | Append-only slots (human) |
| License slip | AGPL code copy = legal risk | Plan/API-only rule + compliance pack |
| Fake success temptation | Trust damage | Boss per-wave verify; honest LIMIT allowed |
| Queue wipe (app restart) | Orders lost | `docs/QUEUE_ACTIVE_ORDERS.md` durable copy |

---

## GOVERNANCE (chalta rahega)

- Boss (Hassan) verify karta hai; worker integrate karta hai — "ik ik kar ke".
- Har wave: report + QUEUE_NEXT log; har phase: golden/gate/audit/scorecard.
- No hidden/scheduled work, no destructive actions, no new API keys without Hassan.
- Keys masked last-4; Twilio forbidden; OmniRush closed; Gmail untouched.
- Self-code changes sirf `evolve ask/approve` ke baad.

---

## HUMAN ACTION CHECKLIST (priority order)

1. **C: disk cleanup approve** (critical — corruption risk).
2. **Mega re-auth** + backup heal.
3. **OneDrive repair** (27 files).
4. **SIM insert** (remote/SMS lane).
5. **Mic permission** (voice-in lane).
6. **GPU/cloud decision** (local big models).
7. **Platform keys** — YouTube, Shopify, Amazon, Stripe/Plaid (jab pillar start ho).
8. **Live trading** — sirf paper proof ke baad, explicit approve.
