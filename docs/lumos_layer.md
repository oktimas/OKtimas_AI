# Lumos Layer v1.0 — repo #44 (MIT)

**Source:** https://github.com/allenai/lumos · **License:** MIT
(AllenAI / AI2; house-impl, upstream code copied nahi)
**Paper:** Agent Lumos: Unified and Modular Training for Open-Source Language Agents (Yin et al., 2311.05657)
**Native module:** `brain/lumos_layer.py` · **Tool:** `lumos` ·
**Tests:** `tests/test_lumos_layer.py` (47 tests OK)

## Kya adopt kiya gaya

Lumos ka **modular agent architecture** — teen alag modules + unified
trace — **stdlib-only house port**, offline, zero API key (upstream
LLAMA-2 fine-tune + DeepSpeed + CUDA + GPT-4 annotation stack ke bina):

| Lumos concept | OKtimas function |
|---|---|
| Planning module (goal → subgoals) | `plan(task)` — deterministic decomposition w/ intent kinds (research/build/fix/analyze/plan/act) + optional LLM hook |
| Grounding module (subgoal → tool action) | `ground(subgoal)` — **intent-pattern registry**: calc/time/search/read/write/summarize/verify/report/think |
| Execution module (action → observation) | `execute(tool, args)` — local safe executor + `set_executor` hook |
| Iterative formulation | `run_lumos(task, "iterative")` — observe → re-plan feedback loop (verify/deliver steps prior observation receive karte hain) |
| Onetime formulation | `run_lumos(task, "onetime")` — plan-all → ground-all → execute-all |
| Unified data format | `unified_format(task)` — `{plan, actions, observations, output}` training-data shape (OKTIMAS data engine ke liye exportable) |

**Grounding registry** hi Lumos ka asli khazana hai — abstract subgoal ko
concrete `{tool, args}` mein map karna. Ye pattern Real Benchmarks /
agentic tasks mein direct kaam aata hai.

**Extras (OKTIMAS house):** run history (`brain/data/lumos_state.json`,
env `OKTIMAS_LUMOS_STATE`), redacted `super_guard.AuditLog`
(`OKTIMAS_LUMOS_AUDIT`), LLM/executor fail → offline fallback.

## Commands (master brain)

```
lumos check
lumos plan <task>                  # sirf planning module
lumos ground <subgoal>             # sirf grounding module
lumos run <task> [iterative|onetime]
lumos format <task>                # unified trace export (JSON)
lumos tools                        # grounding registry dump
lumos history [n]
lumos audit [n]
```

Aliases: `lumos` | `agentlumos`.

## Tool bridge

```python
from brain.tool_registry import TOOLS
TOOLS["lumos"]["func"]("run", text="research AI safety", formulation="iterative")
TOOLS["lumos"]["func"]("ground", text="calculate 12 + 8")
TOOLS["lumos"]["func"]("format", text="build a CLI parser")
```

Params: `op, text, formulation, limit`. Bridge hamesha string return
karta hai — raise nahi karta.

## Optional hooks

```python
from brain import lumos_layer as lm
lm.set_llm(lambda module, prompt: my_llm(prompt))        # plan/ground via LLM
lm.set_executor(lambda tool, args: my_tool(tool, args))  # custom execution
```

## Attribution (MIT §3)

Upstream: *Agent Lumos* — Da Yin, Faeze Brahman, Abhilasha Ravichander,
Khyathi Chandu, Kai-Wei Chang, Yejin Choi, Bill Yuchen Lin;
https://github.com/allenai/lumos, MIT License. Ye module OKTIMAS ka
original house implementation hai; upstream se koi code file copy nahi
ki gayi.
