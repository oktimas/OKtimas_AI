# OKTIMAS Hubs + Mind — 2026-11/12 docs

Chaar naye core layers (sab stdlib-only, offline-capable, never-raises,
redacted audit via `brain/super_guard.py` AuditLog reuse, state env-vars se
overridable):

## 1. brain/skill_hub.py — SKILL HUB v1.0.0
- **Kya:** saari skills EK index mein. Roots (priority): native (0),
  taught (-1, custom TEACH_DIR), skills (1), anthropic (2),
  claude-skills-collection (3), skills_world (4) + user roots
  (`add_root`). Recursive SKILL.md walk, SKIP_DIRS (backups/archive/...).
- **Search:** BM25 (name 5.0 / keywords 3.0 / desc 1.5 / category 1.5 /
  headings 1.0 / body 0.25), Roman-Urdu→English synonym expansion
  (`tarjuma→translate`, `banao→make/create`...), usage boost,
  name-all-terms x1.8, exact-name x1.5.
- **Progressive disclosure:** meta → summary → full (60k cap) → bundle.
- **Trust scan:** context-aware (code-fence vs prose vs quoted mention);
  risk: clean/caution/unsafe. Unsafe sirf `allow` ke baad auto-use.
  Triage hai, guarantee nahi.
- **Teach:** `skill teach <naam>: <text>` → native pack (slug sanitize,
  overwrite confirm-gated).
- **State:** env `OKTIMAS_SKILL_HUB_{ROOTS,STATE,CACHE,USAGE,AUDIT,TEACH_DIR}`.
  Disk cache (size+mtime_ns keys) → cold build ~60-110s (ek dafa), baad mein instant.
- **Measured (2026-12-02):** 15,499 unique skills (ESCO 13,959 CC-BY-4.0,
  O*NET 499, vibeship 422, community 137+36+31..., anthropic 19, native 13),
  risk 15,480 clean / 9 caution / 10 unsafe (sab blocked by default).

## 2. brain/memory_hub.py — MEMORY HUB v1.0.0
- **Kya:** 17 memory backends ka facade. `recall` = fan-out → normalize →
  RRF fusion (k=60, core/letta/master prio boost x1.15). Har hit ka
  `backends` list (kis kis ne confirm kiya) dikhta hai.
- **Write:** sirf core engine (duplicate-storage nahi) + optional mirror
  (letta-archival / cognee). Consent gate (`memory_capture_allowed`) honest.
- **Forget:** dry-run (`find`) → `delete` sirf confirm yes/confirm/haan.
- **Status:** 16/16 backends OK (measured). env `OKTIMAS_MEMORY_HUB_{ON,OFF,STATE,AUDIT}`.
- Adapter sab defensive (shape kuch bhi — list/dict/str/obj — kabhi nahi tootta);
  backend fail ho to baqi chalte hain, error status mein.

## 3. brain/say.py — SAY LAYER v1.0.0
- **Kya:** "bas bolo" — fact sentence (`mera favorite khana biryani hai`)
  → fact write (hub + facts store); recall question (`...kya hai?`) → fused
  recall; `yaad rakho: X` → explicit note; `X kaise karun` → best skill.
  Kuch aur → None (brain ka baqi path chalta hai). Deterministic, no LLM.
- master_brain._process mein nl_agent se PEHLE hook.

## 4. brain/mind.py — OKTIMAS MIND v1.0.0
- **Kya:** leader ka dimmag. `mind <sawal>` / `mind decide/plan/review/rank/
  brainstorm/postmortem`. Pipeline: frame → retrieve (skills/memory/lessons,
  env `OKTIMAS_MIND_RETRIEVE=0` se band) → mental models (**60 curated,
  2026-12-04: 36 base + 24 naye** — first-principles, inversion, pre-mortem,
  EV, moat, leverage, amanah, five-whys, steelman, blast-radius,
  zero-trust, defense-in-depth, guardrails, cobra-effect, flywheel...) →
  perspectives (LLM x 3-6) → synthesize → critique (revise x<=2, deep only)
  → journal.
- **Decision journal:** append-only `brain/data/mind_journal.jsonl`;
  `mind postmortem <id> <natija>` → lesson; `mind lessons` future decisions
  mein inject; `mind calibration` confidence-vs-outcome (brier-lite).
- **LLM down:** honest skeleton (frame + models + questions), fake answer nahi.
- `mind providers` = LLM chain health ledger (read-only).
- **Honest had:** model ka raw IQ provider set karta hai; mind EK model se
  effective intelligence barhata hai (structure + retrieval + verification +
  learning). Kisi frontier model se beat ka claim sirf naape hue benchmark
  par hoga (Real Benchmarks engine `benchmarks/` ke sath).

## Wiring
- `tool_registry.py`: tools `skill_hub`, `memory_hub`, `say`, `mind`
  (lazy_bind + entries, wrapper-block ek jagah — wave-regen safe).
- `master_brain.py`: routes `^skill\b`, `^(?:memory hub|memoryhub|memhub)\b`,
  `^mind\b` (LETTA route se pehle); say hook (nl_agent se pehle);
  planner hint (`{skill_hint}` think() prompt mein + rule 11).

## Tests
`tests/test_skill_hub.py` (21), `tests/test_memory_hub.py` (15),
`tests/test_say.py` (13), `tests/test_mind.py` (14) — **63/63 GREEN,
~5s** (sab offline: temp dirs, fake backends, fake LLM, patched consent).

## Mind A/B eval (2026-12-03 — measured, honest)
`scripts/mind_eval_ab.py` — same 4 synthetic tasks, (A) plain LLM 1 call
vs (B) mind pipeline (same model chain — sirf soch ka tareeqa alag), blind
judge (random A/B labels, un-flip logic).

| Mode | Natija | Cost (B vs A) |
|---|---|---|
| fast | tie 2–2 | 4 calls, ~7–19s vs 1 call, ~0–4.6s |
| deep | baseline 3 — mind 1 | ~8–9 calls, ~70–134s vs 1 call |

**Honest reading (chhota sample — trend, proof nahi):**
- Blind-judge quality fast mode par TIE, deep mode par equal-ish/worse —
  aur deep 30x mehnga (134s/answer). Koi winner claim NAHI (4 tasks —
  statistical support impossible).
- Deep ke nuksan ki wajah: perspectives-JSON synthesis chhoti final answer
  banata hai, baseline ki specificity kabhi kabhi behtar rehti hai (T2:
  mind ne 2 part-timers ke liye over-engineered stack diya, judge ne
  "realistic" baseline chuna).
- MIND ki asli value blind-judge se naapi nahi ja sakti: decision journal +
  lessons + calibration + skills/memory retrieval — ye cross-turn features
  hain jo one-shot judge nahi dekh sakta.
- **Rae (system ki):** mind FAST mode ko `mind decide/plan` commands ke liye
  default rakho (structure + journal ki keemat hai), ALWAYS-ON wrapper nahi;
  deep sirf bara one-time faisla. Claude Opus/GPT jaise frontier models se
  beat ka claim naape hue bare benchmark par hoga (Real Benchmarks engine),
  4-task eval par nahi.

## Commands (bolne se)
- `skill <kaam>` / `skill list` / `skill scan X` / `skill teach N: T` / `skill allow|block X`
- `memoryhub recall <q>` / `memoryhub stats` / `memoryhub find <q>` (dry-run) / `memoryhub write <t>`
- `mind <sawal>` / `mind decide|plan|review|rank|brainstorm` / `mind journal` /
  `mind lessons` / `mind calibration` / `mind postmortem <id> <natija>` / `mind providers`
- Baat-cheet (bina command): say layer khud pakadta hai.
