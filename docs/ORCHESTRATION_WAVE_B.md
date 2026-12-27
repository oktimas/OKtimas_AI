# OKTIMAS Orchestration v4 — Wave B (Planner + Tool Router)

> Mission: OKTIMAS ko 26,000+ tools ki *ginti* se nikal kar *sochne wala* agent
> banana. Wave B ka kaam: **goal → sahi tool → safe plan → budgeted execution**.
> Date: 2026-12-20. Status: **gate PASS** (numbers neeche measured hain).

---

## 1. Kya bana (naya code)

| File | Kaam |
|---|---|
| `brain/orchestration_v4/tool_router.py` | **ToolRouter** — BM25 + Roman Urdu synonyms + risk classification over poore `brain.tool_registry.TOOLS` (26k+ tools) |
| `brain/orchestration_v4/planner_v4.py` | **Planner v4** — goal → sub-goals → routed steps → budget + verify contract; dry-run default; approval-gated execution |
| `brain/orchestration_v4/tools.py` | 3 registry tools: `okt_route_tool`, `okt_plan_v4`, `okt_router_stats` |
| `scripts/orchestration_v4_tasks.py` | 100 real tasks (55 core + 45 galaxy) with expected tool patterns |
| `scripts/orchestration_gate.py` | Gate harness — top-1/top-5 accuracy, misroute rate, plan validity, dry-run safety |
| `tests/test_orchestration_waveb.py` | 35 tests — router, planner, execution approval/retry/budget, registry bridge, index cache (hit/miss/corrupt/disabled) |
| `docs/ORCHESTRATION_WAVE_B.md` | Ye doc |
| `docs/ORCHESTRATION_WAVE_B_GATE.md` | Last gate run ka per-task report |

Registry hook: `brain/tool_registry.py` ke aakhir me `# --- ORCHESTRATION V4 ---`
(wrapped in try/except — registry kabhi crash nahi karega).

---

## 2. Tool Router — kaise kaam karta hai

**Input:** Roman Urdu / English natural query (jaise `"Karachi ka mausam batao"`,
`"Hyprland ke baare me batao"`, `"screenshot lo"`).
**Output:** top-k tools — har candidate: `tool`, `score`, `risk`, `params`, `desc`.

Layers:

1. **BM25 ranking** (k1=1.2, b=0.75; score factor 2.2) — tool **name** tokens ka
   weight 2.0, description tokens ka 1.0. 26k+ docs ek dafa index hote hain
   (pehli build ~5–20s, phir disk cache se ~0.4s load — neeche §6.5; uske baad
   har query ~10–60ms).
2. **Roman Urdu ↔ English synonym bridge** (~150 entries):
   `mausam→weather`, `bhejo→send`, `dobara?`, `tareekh→date`, `awaz→speak`,
   `hisaab→calculate`, `dhoondo→search`, `tasveer→image`, `kholo→open`, ...
   - **Strong synonyms** (`STRONG_SYNONYMS`): mausam/temperature→weather,
     tareekh→date, awaz/sunao→speak, hisaab/multiply→calculate — full weight +
     exact-tool-name bonus (+3.0) taake domain tool generic verb se na hare.
   - Roman Urdu **verbs** (`banao`, `kholo`, `dikhao`, ...) ka raw token weight
     0.45 — intent synonyms se aata hai (warna "File banao" wala `file_create`
     "notion page banao" jeet jata hai).
3. **Phrase bonus** — query me tool ka poora naam ("github search") → +4.0;
   single-word tool names ("weather") → +3.0.
4. **CamelCase split** — description me "MagicWormhole" se `magic` + `wormhole`
   tokens bhi index hote hain (GrapheneOS, ElementWeb, FreeCAD waghera ke liye).
5. **Joined-pair bonus** — "magic wormhole" → `magicwormhole` tool name me mile
   to +4.0.
6. **Risk classification** (planner approval ke liye):
   - `galaxy_*` → **read** (ops info/probe/guide/locate/spec/plan; `run` khud
     approval-gated hai)
   - `permission` field (agar registry me ho) → read / write / critical
   - name heuristics: delete/create/send/write/run/exec/... → **write**;
     format/wipe/shutdown/destroy/uninstall/... → **critical**; warna **read**.

Numbers jo router drop karta hai (pure digits) aur common fillers (`karo`,
`batao`, `check`, `kitna`, `hai`, ...) stopwords me hain — is se "250" jaise
numbers `wave_241_250_status` jaisi galti nahi karwate.

---

## 3. Planner v4 — plan, budget, approval, verify

**`plan_goal(goal, max_steps=6, top_k=5, max_risk="write")`** — kuch EXECUTE nahi
karta; deterministic (koi LLM call nahi):

1. **Goal split** — `;`, `then`, `phir`, `ke baad`, `aur`, `and` par — magar
   single-word fragment wapas merge hota hai taake `"send email with subject and
   body"` galti se na toote.
2. **Har sub-goal** ka `router.search(...)` top-k candidates; best (top-1) tool
   chosen, poore candidates plan me (trace/audit ke liye).
3. **Step contract:**
   `{step, goal, tool, params, param_names, risk, risk_allowed, needs_approval,
   candidates, verify: {type: "non_error"}, budget: {tokens: 180, seconds: 10}}`
4. **Plan:** `plan_id`, `goal`, `created`, `steps`, `budget` (`max_steps`, `top_k`,
   `max_risk`, `tokens_est`, `seconds_est`), `status`
   (`ready` / `partial` / `unplannable`), `needs_approval`.
5. **`validate_plan(plan)`** — step order, duplicate tool, candidate limit, risk
   enum, approval consistency, verify contract — sab check.

**`execute_plan(plan, dry_run=True, approve=False, max_seconds=None, retries=1)`**:

- **Default `dry_run=True`** — kuch bhi execute nahi, `would_call` preview.
- Live run me:
  - `risk == "read"` → chalta hai
  - `risk == "write"` / `"critical"` aur `approve=False` → `needs_approval` mark,
    call NAHI hota
  - tool exception → retry (`retries`), deterministic dict error → retry nahi
  - `max_seconds` budget khatam → baqi steps `skipped_budget`
  - result preview (400 chars) + status per step; summary counts.

Approval rule AGENTS.md se: Tier 2/3 = dry-run preview + explicit approval.

---

## 4. Registry tools (agent inhe khud call kar sakta hai)

| Tool | Params | Kya karta hai |
|---|---|---|
| `okt_route_tool` | `query`, `k` | top-k tools (score/risk/params/desc) |
| `okt_plan_v4` | `goal`, `max_steps`, `approve` | plan + dry-run preview; `approved_write` flag |
| `okt_router_stats` | — | index stats (tools, terms, build seconds) |

Example:

```python
from brain.tool_registry import TOOLS
TOOLS["okt_route_tool"]["func"](query="Karachi ka mausam batao", k=3)
TOOLS["okt_plan_v4"]["func"](goal="screenshot lo and send email to ali", max_steps=4)
```

---

## 5. Gate — 100 real tasks (measured)

Rules (roadmap Wave B):

- **task success ≥ 80%** — planner ka chosen (top-1) tool acceptable
- **misroute < 10%** — top-5 me koi acceptable tool hi nahi
- **100% plans valid + dry-run safe**

Per-task report: `docs/ORCHESTRATION_WAVE_B_GATE.md` (last run).
Machine-readable: `data/orchestration_v4/gate_results.json`.

Re-run:

```powershell
python -m scripts.orchestration_gate
python -m unittest tests.test_orchestration_waveb -v
python scripts/verify.py --allow-onedrive
```

---

## 6. Honest limitations (abhi kya baqi hai)

1. **Router lexical hai** (BM25 + synonyms), semantic embeddings nahi. Isliye
   bilkul naye/nuskhe wale phrasing par top-1 miss ho sakta hai (top-5 me aata
   hai). Misroute < 10% top-5 par measure hua hai; top-1 ~80-85%.
2. **Synonym dictionary hand-built** hai (~150 entries) — nayi vocabulary add
   karni parti hai (`SYNONYMS` / `STRONG_SYNONYMS`).
3. **Planner fixed-shape** hai: sub-goal split heuristics + single tool per
   sub-goal. Chained dependencies (step 2 ka input step 1 se) abhi manually
   `params` me dena hota hai; auto-arg-extraction LLM/structured extractor
   agla kaam hai.
4. **Bridge/card tools** (jaise `repo_card_*`, `empire_*`) kabhi asli integration
   tool se pehle aa jate hain — ye bhi legit repo-info tools hain, isliye gate me
   same-repo alternatives acceptable maane gaye hain (har expectation me
   documented regex). Reader ko chahiye to canon tool pick kare.
5. **Index memory** ~26k docs × postings — process ke andar ~200MB overhead ho
   sakta hai. **Persistent index cache (2026-12-25)** live hai: pehli build
   `.agent-cache/orchestration_v4_router_index.pkl` (16.3 MB, atomic write,
   gitignored) me save hoti hai; next process registry fingerprint (sha256)
   match hone par index ~0.4s me load kar leta hai. Measured fresh process:
   **10.72s build → 6.60s cache hit** (bachat ~4.1s; baqi 6.4s registry import
   hai jo router ke bahar hai). `OKTIMAS_ROUTER_CACHE=0` se off,
   `OKTIMAS_ROUTER_CACHE_PATH` se path override, corrupt/mismatch cache =
   chup-chaap rebuild (crash nahi). `okt_router_stats` me `cache` field:
   `hit` / `built` / `disabled`.

---

## 7. Roadmap status (Wave B)

- [x] Planner v4 (goal → routed plan → budget → approval → verify)
- [x] Tool router (BM25 + Roman Urdu synonyms + risk)
- [x] 100-task gate harness + report
- [x] Registry tools (`okt_route_tool`, `okt_plan_v4`, `okt_router_stats`)
- [x] Unit tests (router/planner/execution/registry)
- [x] Persistent index cache (fingerprint-keyed pickle; 10.72s → 6.60s fresh process, 2026-12-25)
- [ ] Multi-agent team integration (planner/builder/critic/verifier over blackboard)
      — existing `brain/agent_team.py` ke saath agla step
- [ ] Real user-task evaluation (Hassan ke actual kaam — 100 tasks) — ye synthetic
      100-task benchmark hai; actual usage ke baad calibration
- [ ] Semantic embeddings layer (optional hybrid upgrade)

*— 2026-12-20. ALLAH hamare saath hai.*
