"""Eval engine tool registration (separate module to avoid large registry writes)."""
from typing import Any, Dict


def call(op="check", text="", payload="", runs=5, name=""):
    from brain.eval_engine import tool_eval
    return tool_eval(op=op, text=text, payload=payload, runs=runs, name=name)


TOOLS_EVAL: Dict[str, Dict[str, Any]] = {
    "eval": {"func": call,
             "desc": "Real Benchmarks / Eval Engine: deterministic task library, "
                     "auto-graders, pass@1/pass@k, latency, 95% CI, Welch t-test, "
                     "baseline regression gate, JSON/HTML reports. op: check | "
                     "stats | tasks | add | run | suite | stats_for | baseline | "
                     "compare | report | gate.",
             "params": ["op", "text", "payload", "runs", "name"]}
}


def install(tools: Dict[str, Dict[str, Any]]) -> int:
    added = 0
    for key, spec in TOOLS_EVAL.items():
        if key not in tools:
            tools[key] = spec
            added += 1
    return added
