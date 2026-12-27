"""DSPy-style prompt programming for OKTIMAS (offline, deterministic).

DSPy's idea is that prompts are programs: declare a signature, attach examples,
compile the prompt, then score outputs. This module implements that loop without
any LLM dependency, so it can optimize prompt templates and grade predictions
deterministically (token F1 / exact match) and only call a model at runtime.

Inspired by stanfordnlp/dspy (MIT). Independent implementation.
"""

from __future__ import annotations

import json
import os
import re
import time
from typing import Any, Dict, List

_STORE = os.environ.get(
    "OKTIMAS_DSPY_STORE",
    os.path.join(os.path.dirname(__file__), "pca", "dspy_state.json"),
)

_BUILTIN_SIGNATURES = {
    "classify": {
        "inputs": ["text"],
        "outputs": ["label", "confidence"],
        "instructions": "Classify the text. Answer with a single label and a 0-1 confidence.",
    },
    "extract": {
        "inputs": ["text", "fields"],
        "outputs": ["json"],
        "instructions": "Extract only the requested fields. Return valid JSON, no prose.",
    },
    "summarize": {
        "inputs": ["text", "max_words"],
        "outputs": ["summary"],
        "instructions": "Summarize faithfully. No new facts, no opinions.",
    },
    "answer": {
        "inputs": ["question", "context"],
        "outputs": ["answer", "citations"],
        "instructions": "Answer only from context. Cite the sentence ids used.",
    },
}


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def _load() -> Dict[str, Any]:
    try:
        with open(_STORE, encoding="utf-8") as f:
            raw = json.load(f)
        if not isinstance(raw, dict):
            raise ValueError
        raw.setdefault("signatures", {})
        raw.setdefault("examples", [])
        raw.setdefault("experiments", [])
        return raw
    except Exception:
        return {"signatures": {}, "examples": [], "experiments": []}


def _save(state: Dict[str, Any]) -> None:
    os.makedirs(os.path.dirname(_STORE), exist_ok=True)
    tmp = _STORE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)
    os.replace(tmp, _STORE)


def define_signature(name: str, inputs: List[str], outputs: List[str],
                     instructions: str = "") -> dict:
    """Register a reusable signature."""
    name = str(name or "").strip()
    inputs = [str(i).strip() for i in inputs or [] if str(i).strip()]
    outputs = [str(o).strip() for o in outputs or [] if str(o).strip()]
    if not name or not inputs or not outputs:
        return {"ok": False, "error": "name, inputs and outputs are required"}
    state = _load()
    state["signatures"][name] = {
        "inputs": inputs, "outputs": outputs,
        "instructions": instructions or f"Produce {', '.join(outputs)} from {', '.join(inputs)}.",
    }
    _save(state)
    return {"ok": True, "signature": name}


def get_signature(name: str) -> dict:
    sig = _load()["signatures"].get(name) or _BUILTIN_SIGNATURES.get(name)
    return dict(sig or {})


def list_signatures() -> List[str]:
    return sorted(set(_BUILTIN_SIGNATURES) | set(_load()["signatures"]))


def add_example(signature: str, inputs: Dict[str, Any], output: Any) -> dict:
    """Attach a few-shot example to a signature."""
    state = _load()
    state["examples"].append({"signature": signature, "inputs": inputs,
                              "output": output, "at": _now()})
    _save(state)
    return {"ok": True, "examples_for_signature":
            sum(1 for e in state["examples"] if e["signature"] == signature)}


def _examples_for(signature: str, limit: int = 5) -> List[dict]:
    rows = [e for e in _load()["examples"] if e["signature"] == signature]
    return rows[-max(1, int(limit)):]


def compile_prompt(signature: str, values: Dict[str, Any] = None,
                   demos: int = 3, template: str = "") -> dict:
    """Compile the deterministic prompt text for a signature."""
    sig = get_signature(signature)
    if not sig:
        return {"ok": False, "error": f"unknown signature: {signature}"}
    values = values or {}
    missing = [i for i in sig["inputs"] if i not in values]
    if missing:
        return {"ok": False, "error": f"missing inputs: {', '.join(missing)}"}

    lines: List[str] = []
    if template:
        lines.append(template.format(**values))
    else:
        lines.append(f"# Task: {signature}")
        lines.append(sig.get("instructions", ""))
        lines.append("")
        lines.append("## Input")
        for name in sig["inputs"]:
            lines.append(f"{name}: {values[name]}")
        for ex in _examples_for(signature, demos):
            lines.append("")
            lines.append("## Example")
            for name in sig["inputs"]:
                if name in ex["inputs"]:
                    lines.append(f"{name}: {ex['inputs'][name]}")
            lines.append(f"output: {json.dumps(ex['output'], ensure_ascii=False)}")
        lines.append("")
        lines.append("## Output format")
        lines.append("JSON with keys: " + ", ".join(sig["outputs"]))

    return {
        "ok": True,
        "signature": signature,
        "prompt": "\n".join(x for x in lines if x is not None),
        "chars": len("\n".join(lines)),
    }


def _tokens(text: Any) -> List[str]:
    return re.findall(r"[a-z0-9]+", str(text).lower())


def evaluate(prediction: Any, reference: Any) -> dict:
    """Score a prediction against a reference (exact + token F1 + containment)."""
    p_text, r_text = str(prediction), str(reference)
    p_tok, r_tok = _tokens(prediction), _tokens(reference)
    exact = p_text.strip().lower() == r_text.strip().lower()
    if not p_tok or not r_tok:
        f1 = 1.0 if exact else 0.0
    else:
        common = 0
        remaining = list(r_tok)
        for t in p_tok:
            if t in remaining:
                remaining.remove(t)
                common += 1
        precision = common / len(p_tok)
        recall = common / len(r_tok)
        f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
    return {
        "exact": exact,
        "token_f1": round(f1, 4),
        "contains_reference": r_text.strip().lower() in p_text.strip().lower(),
        "score": round(1.0 if exact else f1, 4),
    }


def optimize(signature: str, templates: List[str], examples: List[Dict[str, Any]]) -> dict:
    """Pick the template with the best mean token F1 on the given examples.

    examples: [{"inputs": {...}, "reference": "..."}]
    Deterministic and model-free; used to choose prompt wording before deployment.
    """
    if not templates:
        return {"ok": False, "error": "no templates"}
    if not examples:
        return {"ok": False, "error": "no examples"}
    scores = []
    for tpl in templates:
        vals = []
        for ex in examples:
            built = compile_prompt(signature, ex.get("inputs", {}), demos=0, template=tpl)
            if not built.get("ok"):
                vals.append(0.0)
                continue
            vals.append(evaluate(built["prompt"], ex.get("reference", ""))["score"])
        scores.append({"template": tpl, "mean_score": round(sum(vals) / len(vals), 4)})
    scores.sort(key=lambda x: x["mean_score"], reverse=True)
    state = _load()
    state["experiments"].append({"signature": signature, "at": _now(), "ranking": scores})
    del state["experiments"][:-50]
    _save(state)
    return {"ok": True, "signature": signature, "best": scores[0], "ranking": scores}


def handle_dspy_command(text: str, raw: str = "") -> str:
    """Tiny CLI: `dspy signatures | dspy show <sig> | dspy compile <sig> <json>`."""
    parts = (text or "").split()
    if not parts or parts[0] in ("help", ""):
        return "dspy signatures | dspy show <sig> | dspy compile <sig> <json>"
    cmd = parts[0].lower()
    if cmd == "signatures":
        return "\n".join(list_signatures())
    if cmd == "show" and len(parts) > 1:
        return json.dumps(get_signature(parts[1]), ensure_ascii=False, indent=2)
    if cmd == "compile" and len(parts) > 1:
        try:
            values = json.loads(raw.split(" ", 2)[2]) if raw.count(" ") >= 2 else {}
        except json.JSONDecodeError:
            return "invalid JSON values"
        return json.dumps(compile_prompt(parts[1], values), ensure_ascii=False, indent=2)
    return "unknown command; try: dspy help"


__all__ = ["define_signature", "get_signature", "list_signatures", "add_example",
           "compile_prompt", "evaluate", "optimize", "handle_dspy_command"]
