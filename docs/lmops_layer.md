# LMOps Layer v1.0 — repo #45 (MIT)

**Source:** https://github.com/microsoft/LMOps · **License:** MIT
(Microsoft Corporation; house-impl, upstream code copied nahi)
**Native module:** `brain/lmops_layer.py` · **Tool:** `lmops` ·
**Tests:** `tests/test_lmops_layer.py` (35 tests OK)

## Kya adopt kiya gaya

LMOps ek research monorepo hai ("General technology for enabling AI
capabilities w/ LLMs and MLLMs"). Is layer ne uske OKTIMAS-relevant
prompt-ops ideas ko **stdlib-only, offline, zero-API-key** native port
mein liya:

| LMOps idea (subproject) | OKtimas function |
|---|---|
| Promptist / prompt_optimization (APO) | `put_prompt/get_prompt/list_prompts` — versioned prompt registry ({{vars}}, tags), `render_prompt` |
| Structured Prompting (long-context scaling) | `pack_structured(text, budget_chars)` — section/budget packer, kept/dropped/approx_tokens |
| CED-ICL / UPRISE / LLM-Retriever (demo selection) | `select_exemplars(query, examples, k)` — relevance + diversity (MMR-lite), offline |
| Prompt optimization loop | `score_candidate(name, candidate)` — heuristic scorer (structure/vars/format) ya `set_scorer(fn)` hook; best version auto-promote |

**Note:** repo mein pehle se `awesome_llmops_integration.py` (tensorchord
Awesome-LLMOps, alag stub adapter) maujood hai — ye module Microsoft
LMOps research concepts ka alag native layer hai, conflict nahi.

**Extras:** run history (`brain/data/lmops_state.json`,
env `OKTIMAS_LMOPS_STATE`), redacted `super_guard.AuditLog`
(`OKTIMAS_LMOPS_AUDIT`).

## Commands

```
lmops check
lmops put <name> :: <template>
lmops get <name>
lmops list
lmops render <name> :: k=v,k=v
lmops pack <text> [budget_chars]
lmops select <query> :: ex1||ex2||ex3 [k]
lmops score <name> :: candidate
lmops history [n] | lmops audit [n]
```

## Tool bridge

```python
from brain.tool_registry import TOOLS
TOOLS["lmops"]["func"]("put", name="sum", template="Summarize {{text}} as JSON")
TOOLS["lmops"]["func"]("render", name="sum", vars="text=hello")
TOOLS["lmops"]["func"]("select", query="python class", examples="python lists||banana||python decorators", k=2)
```

## Attribution (MIT)

Upstream: microsoft/LMOps — Microsoft Corporation, MIT License,
https://github.com/microsoft/LMOps. House implementation; upstream code
copy nahi kiya gaya.
