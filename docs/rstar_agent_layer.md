# rStar Agent Layer v1.0 — repo #42 (MIT)

**Source:** https://github.com/microsoft/rStar · **License:** MIT
(Microsoft Copyright (c) — standard text; house-impl, upstream code
copied nahi)
**Paper:** rStar2-Agent: Agentic Reasoning Technical Report (Shang et al., 2508.20722)
**Native module:** `brain/rstar_agent_layer.py` · **Tool:** `rstar` ·
**Tests:** `tests/test_rstar_agent_layer.py` (37 tests OK)

## Kya adopt kiya gaya

rStar2-Agent ke teen core ideas — **stdlib-only house port**, offline,
zero API key (upstream verl RL + Redis + vLLM + GPU stack ke bina):

| rStar2-Agent concept | OKtimas function |
|---|---|
| Agentic reasoning loop (plan→act→observe→verify→reflect) | `plan(goal)` + `run_trajectory(goal)` — deterministic steps, full trace |
| GRPO-RoC (Resample-on-Correct) trajectory selection | `roc_select(traces, ...)` — exact upstream `down_sampling_config` knobs |
| Trajectory reward (error ratio + answer format) | `reflect(trace_obj)` → `{reward, error_ratio, answer_format_ok, notes}` |
| Code Judge | **REUSE** `brain.sandbox_layer.run_code` (E2B-style jail) — duplicate judge nahi banaya |

**RoC config (upstream defaults):** `down_sample_to_n=16`,
`reject_equal_reward=True`, `roc_error_ratio=True`,
`roc_answer_format=True`, `min_zero_reward_trace_num=2`,
`min_non_zero_reward_trace_num=2` (hard floors — equal-reward unhe skip
nahi kar sakta).

**Use case:** OKTIMAS ke Real Benchmarks eval engine mein — kisi bhi
agent/run ke traces ko reward + error-ratio + format se rank karke
best-N select karna (benchmark trace filtering).

**Extras (OKTIMAS house):** run history (`brain/data/rstar_state.json`,
env `OKTIMAS_RSTAR_STATE`), redacted `super_guard.AuditLog`
(`OKTIMAS_RSTAR_AUDIT`).

## Commands (master brain)

```
rstar check
rstar plan <goal>              # deterministic step plan
rstar run <goal>               # full agentic loop + trace + reward
rstar judge <code>             # code verify via sandbox_layer (reuse)
rstar roc <traces-json> [n]    # RoC trajectory selection
rstar reflect <trace-json>     # score a trajectory
rstar history [n]
rstar audit [n]
```

Aliases: `rstar` | `rstar2` | `rstar2agent`.

**RoC compact trace format** (JSON ke baghair):
`id:reward:error_ratio:fmt` — `p1:1.0:0.0:ok;z1:0.0:0.5:no;p2:0.5:0.1:ok`

## Tool bridge

```python
from brain.tool_registry import TOOLS
TOOLS["rstar"]["func"]("run", text="calculate 12 + 8")
TOOLS["rstar"]["func"]("roc", traces="p1:1.0:0.0:ok;z1:0.0:0.5:no")
TOOLS["rstar"]["func"]("judge", code="print(2 + 2)")
```

Params: `op, text, code, traces, limit`. Bridge hamesha string return
karta hai — raise nahi karta.

## Attribution (MIT §3)

Upstream: *rStar2-Agent* — Microsoft Corporation, MIT License,
https://github.com/microsoft/rStar. Ye module OKTIMAS ka original house
implementation hai; upstream se koi code file copy nahi ki gayi.
