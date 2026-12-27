# MISSION ROADMAP — OKTIMAS ko duniya ka sab se powerful agent banane ka plan
_target: 2027 se pehle · owner: Hassan · engineer: OKTIMAS agent_

> Ye doc "kaise jeetenge" ka plan hai — jhoot nahi, sirf woh cheezein jo measure
> ho sakti hain. Har phase ke saath **evidence** likha hai ke kaam hua ya nahi.

---

## 0. Ab kahan hain (measured 2026-12-18)

| cheez | value | evidence |
|---|---|---|
| brain modules | 16,716 | `python scripts/empire_audit.py` |
| syntax errors | **0** | audit section 1 |
| registered tools | 6,300+ | tool registry |
| repo coverage (sab lists) | **6,826 / 6,826** | `final_coverage_check.py` |
| full clones | 1,438 | `clone_integrity_check.py` |
| metadata-verified repos | 4,959 | cards |
| dead URLs (404) | 429 | cards `unavailable` |
| repo cards | 7,132 | `repo_cards.json` |

**Seedha matlab:** breadth bohat hai (tools + repos), magar *depth aur proof* kam
hai — bahut se tools "plan/spec" dete hain, real execution kam. Agla kaam
breadth barhana nahi, **depth + proof** hai.

---

## 1. Jeet ki definition (measurable, 5 metrics)

1. **Task success** — 500 real tasks ka suite, pass@1 ≥ 85% (abhi baseline
   measure karna hai).
2. **Reliability** — 10 repeats par variance < 3%.
3. **Speed** — median task latency < 30s; startup < 2s.
4. **Cost** — per successful task < $0.05 (local-first, smart routing).
5. **Safety** — destructive actions: 0 unapproved; injection success rate 0%.

In paanch ke bagair "sab se powerful" ka dawa jhoot hai.

---

## 2. Phases (har phase ke baad evidence)

### Phase A — Truth & Stability (1-2 hafte)
- [x] Repo coverage 100% (`final_coverage_check.py` → 0 missing)
- [x] Clone integrity (859 jhoote claims repair)
- [x] Syntax audit: 16,716 modules, **0 errors**
- [x] Dead weight: 341 zero-byte files quarantined, 13 empty dirs removed
- [x] Tool smoke test: 259/264 (98.1%) no-arg ok
- [x] `verify.py --allow-onedrive` **GREEN** (2026-12-19: doctor, registry 26,992 tools,
      tool_specs, resilience 20/20, empire 9,725 rows GREEN, ledger)
- [ ] Stubs: 1,054 — unused quarantine / used fix (`scripts/stub_triage.py`)
- [ ] Full test suite 0 failures (`scripts/run_tests.py`)
- [ ] Startup time measured + budget (< 2s)

### Phase B — Depth over breadth (2-4 hafte)
- Har "plan-only" tool ke liye **1 real execution path** (network ya local action)
- Top 100 tools ko real inputs ke saath verify (`scripts/audit_b14_ops.py` style)
- Benchmark suite: 200 coding + 100 research + 100 agentic + 50 safety tasks
- Har tool ka `{"ok": ...}` contract + timeout + permission gate

### Phase C — Memory & Autonomy (4-6 hafte)
- Long-term memory: episode store + retrieval (already partial) → resurrection test
- Self-improvement loop: failing task → diagnosis → patch → retest (evidence log)
- Multi-agent orchestration: planner/worker/critic with cost caps

### Phase D — Proof & Distribution (6-8 hafte)
- Public leaderboard (apne benchmark ka) + methodology doc
- One-click install (Windows installer already exists) + onboarding
- Reports: PDF/HTML dashboard (purple neon style), trace replay

### Phase E — Scale (before 2027)
- Cloud execution offload (heavy tasks)
- Plugin/skill marketplace (external devs)
- Revenue paths jo agent ki power se aate hain:
  1. **Automation-as-a-service** (business workflows)
  2. **Agent benchmarks / eval-as-a-service**
  3. **Private deployments** (self-hosted enterprise)
  (Multi-billion valuation ka dawa revenue + users ke bagair adhoora hai — is liye
  ye phase product/business work hai, sirf code nahi.)

---

## 3. Aaj ka turant kaam (is session)
1. Audit report → `docs/EMPIRE_AUDIT.md`
2. Dead weight cleanup (dry-run → apply)
3. Top-20 broken/basic modules fix ya quarantine
4. Roadmap ke Phase A checkboxes update

---

## 4. Rules (mission discipline)
- **Koi fake completion nahi** — har claim ke saath script/measurement.
- **Safety pehle** — destructive action = explicit approval.
- **Local-first, cloud optional** — privacy + cost.
- **Breadth se pehle depth** — 100 working tools > 10,000 stubs.
- Har hafte: `verify.py`, tests, audit — teeno ka result log karna.
