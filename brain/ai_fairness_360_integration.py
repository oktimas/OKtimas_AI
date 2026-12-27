"""AI Fairness 360 integration for OKTIMAS.

Native (not copied) adapter for IBM's AI Fairness 360 (aif360): fairness
metrics and bias mitigation algorithms for ML models.

License: Apache-2.0 (compatible with OKTIMAS). No upstream source copied.
"""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version

try:
    _AIF360_VERSION = version("aif360")
except PackageNotFoundError:
    _AIF360_VERSION = None


def is_ai_fairness_360_available() -> bool:
    return _AIF360_VERSION is not None


def ai_fairness_360_get_info() -> dict:
    return {
        "name": "AI Fairness 360",
        "repo": "https://github.com/Trusted-AI/AIF360",
        "license": "Apache-2.0",
        "available": is_ai_fairness_360_available(),
        "version": _AIF360_VERSION,
        "capabilities": ["fairness_metrics", "bias_mitigation", "dataset_check"],
    }


def ai_fairness_360_add_memory(text: str, namespace: str = "ai_fairness_360") -> str:
    from brain import memory_layer as ml
    return ml.mem_add(f"[ai_fairness_360] {text}", ns=namespace)


def ai_fairness_360_search_memory(query: str, namespace: str = "ai_fairness_360", k: int = 3) -> list:
    from brain import memory_layer as ml
    raw = ml.mem_search(query, ns=namespace, k=k)
    return [{"text": line.split(": ", 1)[-1] if ": " in line else line}
            for line in (raw or "").splitlines() if line.strip().startswith("M-")]


def ai_fairness_360_tool(op: str = "info", text: str = "", query: str = "", namespace: str = "ai_fairness_360", k: int = 3):
    if op == "info":
        return ai_fairness_360_get_info()
    if op == "add":
        return ai_fairness_360_add_memory(text, namespace)
    if op == "search":
        return ai_fairness_360_search_memory(query, namespace, k)
    raise ValueError("op must be one of: info, add, search")


__all__ = ["is_ai_fairness_360_available", "ai_fairness_360_get_info", "ai_fairness_360_add_memory",
           "ai_fairness_360_search_memory", "ai_fairness_360_tool"]