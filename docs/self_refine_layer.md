# Self-Refine Layer v1.0 — repo #41 (Apache-2.0)

**Source:** https://github.com/madaan/self-refine · **License:** Apache-2.0
(standard text verified 2026-12-03; house-impl — upstream code copied
nahi, idea + task-shape adopt kiya gaya)
**Native module:** `brain/self_refine_layer.py` · **Tool:** `selfrefine` ·
**Tests:** `tests/test_self_refine_layer.py` (31 tests OK)

## Kya adopt kiya gaya

Self-Refine paper (Madaan et al., 2303.17651) ka **iterative
self-feedback loop** — LLM-heavy upstream (prompt-lib + OpenAI) ke bina
**stdlib-only house port**, offline, zero API key:

| Self-Refine concept | OKtimas function |
|---|---|
| Init prompt (initial output) | `generate_initial(task, inp)` |
| Feedback prompt (scored critique) | `generate_feedback(task, out, inp)` — 5 criteria × 1..5 = 25 total, upstream `SCORES` shape |
| Iterate prompt (refine w/ feedback) | `refine_once(task, out, fb)` — deterministic operators |
| Stopping criteria | score ≥ 22/25 (converged) ya max-iterations (cap 10) |
| Task runners (acronym/readability/commongen/GSM) | task profiles: `general \| acronym \| code \| summary` |
| LLM sampling | optional `set_llm(fn)` hook — default offline heuristics |

**Refine operators** (deterministic): whitespace/filler cleanup, repeated
word + repeated sentence dedupe, sentence casing + terminal punctuation,
summary keyword-coverage boost, code blank-line collapse.

**Scoring criteria:** clarity, completeness, structure, concision,
correctness (har ek 1–5, `Total score: X/25` jaise upstream mein).

**Extras (OKTIMAS house):** run history (`brain/data/self_refine_state.json`,
env `OKTIMAS_SELFREFINE_STATE`), redacted `super_guard.AuditLog`
(`OKTIMAS_SELFREFINE_AUDIT`), LLM-fail → offline fallback.

## Commands (master brain)

```
selfrefine check
selfrefine run <text> [task] [max_iter]
selfrefine feedback <text> [task]      # sirf feedback step
selfrefine refine <text> [task]        # sirf ek iterate step
selfrefine tasks
selfrefine history [n]
selfrefine audit [n]
```

Aliases: `selfrefine` | `self_refine` | `self-refine`.

## Tool bridge

```python
from brain.tool_registry import TOOLS
TOOLS["selfrefine"]["func"]("run", text="draft...", task="general", max_iter=3)
TOOLS["selfrefine"]["func"]("feedback", text="draft...")
```

Params: `op, text, task, max_iter, limit`. Bridge hamesha string return
karta hai — raise nahi karta.

## Optional LLM hook

```python
from brain import self_refine_layer as sr
sr.set_llm(lambda task, prompt: my_llm_complete(prompt))  # FEEDBACK:/REFINE: prompts
sr.set_llm(None)  # back to offline
```

## Attribution (Apache-2.0 §4)

Upstream: *Self-Refine: Iterative Refinement with Self-Feedback* — Aman
Madaan et al., https://github.com/madaan/self-refine, Apache-2.0. Ye
module OKTIMAS ka original house implementation hai; upstream se koi code
file copy nahi ki gayi.
