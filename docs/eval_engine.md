# Eval Engine — Real Benchmarks / Phase 5

**Module:** `brain/eval_engine.py` · **Tool:** `eval` · **Route:** `eval ...`
**Tests:** `tests/test_eval_engine.py` (16/16 OK)

## Kya hai
Deterministic, reproducible, fair evaluation — LLM judge nahi, network nahi:
task library → runner → auto-graders → statistics → reports → CI regression gate.

| Component | Detail |
|---|---|
| Task library | 7 built-in (coding/research/agentic/speed/safety) + custom tasks |
| Graders | exact, contains, regex, json, test_cases, safety, callable |
| Metrics | pass@1, pass@k, partial credit, latency, score |
| Statistics | mean, stdev, 95% CI, Welch t-test |
| Baselines | set/compare with significance + regression verdict (GREEN/RED) |
| Reports | JSON + shareable HTML |
| Gate | `eval gate <baseline> <label>` → CI-friendly RED/GREEN |

## Commands
```
eval check | stats | tasks [category] | add <id> <json-spec>
eval run <task-id> [runs] | suite [category] [runs]
eval stats_for <task-id> <label> | baseline <name> <label>
eval compare <name> <label> | report <name> [html] | gate <name> <label>
```

## Python API
```python
from brain import eval_engine as E

E.run_task("code-reverse", 5, None, "baseline")
E.set_baseline("v1", "baseline")
E.run_task("code-reverse", 5, lambda t: "wrong", "candidate")
print(E.compare("v1", "candidate")["verdict"])  # RED
print(E.tool_eval("report", name="v1", text="html")[:100])
```

## Safety / honesty
- Koi network/LLM judge nahi — deterministic graders hi.
- Welch t-test approximate (normal assumption); chhote samples par significance
  "direction" fallback se report hoti hai.
- Score 0..1; partial credit grader-specific hai.

## Config
`OKTIMAS_EVAL_STATE` → `brain/data/eval_engine_state.json` (atomic writes).
