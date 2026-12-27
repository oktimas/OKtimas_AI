"""ranx integration for OKTIMAS.

Provides ranx ranking evaluation capabilities integrated into the OKTIMAS framework.
ranx is a blazing-fast Python library for ranking evaluation, comparison, and fusion.

License: MIT (compatible with OKTIMAS).
Original: https://github.com/AmenRa/ranx

NOTE: No ranx source is copied or vendored here. ranx is used as an optional
dependency; when not installed the integration runs in reference mode.
"""

from __future__ import annotations

import logging

try:
    import ranx as _ranx  # type: ignore
    _RANX_AVAILABLE = True
except Exception:
    _ranx = None
    _RANX_AVAILABLE = False

_logger = logging.getLogger("oktimas.ranx")


def is_ranx_available() -> bool:
    """Check if ranx is installed and available in the current environment."""
    return _RANX_AVAILABLE


def ranx_get_info() -> dict:
    """Return ranx integration info for discovery/registry."""
    return {
        "name": "ranx",
        "repo": "https://github.com/AmenRa/ranx",
        "license": "MIT",
        "available": _RANX_AVAILABLE,
        "capabilities": [
            "is_ranx_available",
            "ranx_get_info",
            "ranx_evaluate",
            "ranx_memory_add",
            "ranx_memory_search",
        ],
    }


def ranx_evaluate(qrels: dict, results: dict, metrics: list | None = None) -> dict:
    """Evaluate ranking results using ranx (reference mode if ranx not installed)."""
    if not _RANX_AVAILABLE:
        return {
            "status": "reference",
            "message": "ranx not installed; install with pip install ranx",
            "qrels_count": len(qrels or {}),
            "results_count": len(results or {}),
            "metrics": metrics or [],
        }
    try:
        from ranx import Qrels, Run, evaluate  # type: ignore
        qrels_obj = Qrels(qrels)
        run_obj = Run(results)
        metric_list = metrics or ["precision@1", "ndcg@10", "map@10"]
        scores = evaluate(qrels_obj, run_obj, metric_list)
        return {"status": "success", "scores": scores, "metrics": metric_list}
    except Exception as e:  # pragma: no cover - defensive
        return {"status": "error", "error": str(e)[:200]}


def ranx_memory_add(text: str, namespace: str = "ranx") -> str:
    """Add a ranx evaluation note to OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ranx_memory_search(query: str, namespace: str = "ranx", k: int = 3) -> list:
    """Search ranx memory using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ranx_record_output(agent_label: str, task: str, output: str) -> None:
    """Record a ranx-related output in the empire kernel action log."""
    from brain import empire_kernel as ek
    ek.record_output(agent_label, task, f"[ranx] {task[:80]}: {output[:300]}")


_integration = None


def get_ranx_integration():
    """Return the shared ranx integration instance."""
    global _integration
    if _integration is None:
        _integration = _RanxIntegration()
    return _integration


class _RanxIntegration:
    def __init__(self, namespace: str = "oktimas") -> None:
        self.namespace = namespace

    def info(self) -> dict:
        return ranx_get_info()

    def evaluate(self, qrels: dict, results: dict, metrics: list | None = None) -> dict:
        return ranx_evaluate(qrels, results, metrics)

    def add_record(self, text: str) -> str:
        return ranx_memory_add(text, namespace=self.namespace)

    def search_records(self, query: str, k: int = 3) -> list:
        return ranx_memory_search(query, namespace=self.namespace, k=k)


__all__ = [
    "is_ranx_available",
    "ranx_get_info",
    "ranx_evaluate",
    "ranx_memory_add",
    "ranx_memory_search",
    "ranx_record_output",
    "get_ranx_integration",
]

_logger.debug("ranx integration loaded")