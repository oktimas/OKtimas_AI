"""pytrec_eval integration for OKTIMAS.

Provides pytrec_eval Information Retrieval evaluation capabilities integrated
into the OKTIMAS framework. pytrec_eval is a Python wrapper around trec_eval.

License: MIT (compatible with OKTIMAS).
Original: https://github.com/cvangysel/pytrec_eval

NOTE: No pytrec_eval source is copied or vendored here. pytrec_eval is used as
an optional dependency; when not installed the integration runs in reference mode.
"""

from __future__ import annotations

import logging

try:
    import pytrec_eval as _pytrec_eval  # type: ignore
    _PYTREC_EVAL_AVAILABLE = True
except Exception:
    _pytrec_eval = None
    _PYTREC_EVAL_AVAILABLE = False

_logger = logging.getLogger("oktimas.pytrec_eval")


def is_pytrec_eval_available() -> bool:
    """Check if pytrec_eval is installed and available."""
    return _PYTREC_EVAL_AVAILABLE


def pytrec_eval_get_info() -> dict:
    """Return pytrec_eval integration info for discovery/registry."""
    return {
        "name": "pytrec_eval",
        "repo": "https://github.com/cvangysel/pytrec_eval",
        "license": "MIT",
        "available": _PYTREC_EVAL_AVAILABLE,
        "capabilities": [
            "is_pytrec_eval_available",
            "pytrec_eval_get_info",
            "pytrec_eval_evaluate",
            "pytrec_eval_memory_add",
            "pytrec_eval_memory_search",
        ],
    }


def pytrec_eval_evaluate(qrels: dict, results: dict,
                         metrics: list | None = None) -> dict:
    """Evaluate IR results using pytrec_eval (reference mode if not installed)."""
    if not _PYTREC_EVAL_AVAILABLE:
        return {
            "status": "reference",
            "message": "pytrec_eval not installed; install with pip install pytrec_eval",
            "qrels_count": len(qrels or {}),
            "results_count": len(results or {}),
            "metrics": metrics or [],
        }
    try:
        metric_list = metrics or ["ndcg", "map", "P.10"]
        evaluator = _pytrec_eval.RelevanceEvaluator(qrels, set(metric_list))
        scores = evaluator.evaluate(results)
        return {"status": "success", "scores": scores, "metrics": metric_list}
    except Exception as e:  # pragma: no cover - defensive
        return {"status": "error", "error": str(e)[:200]}


def pytrec_eval_memory_add(text: str, namespace: str = "pytrec_eval") -> str:
    """Add a pytrec_eval evaluation note to OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pytrec_eval_memory_search(query: str, namespace: str = "pytrec_eval",
                              k: int = 3) -> list:
    """Search pytrec_eval memory using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pytrec_eval_record_output(agent_label: str, task: str, output: str) -> None:
    """Record a pytrec_eval-related output in the empire kernel action log."""
    from brain import empire_kernel as ek
    ek.record_output(agent_label, task, f"[pytrec_eval] {task[:80]}: {output[:300]}")


_integration = None


def get_pytrec_eval_integration():
    """Return the shared pytrec_eval integration instance."""
    global _integration
    if _integration is None:
        _integration = _PytrecEvalIntegration()
    return _integration


class _PytrecEvalIntegration:
    def __init__(self, namespace: str = "oktimas") -> None:
        self.namespace = namespace

    def info(self) -> dict:
        return pytrec_eval_get_info()

    def evaluate(self, qrels: dict, results: dict,
                 metrics: list | None = None) -> dict:
        return pytrec_eval_evaluate(qrels, results, metrics)

    def add_record(self, text: str) -> str:
        return pytrec_eval_memory_add(text, namespace=self.namespace)

    def search_records(self, query: str, k: int = 3) -> list:
        return pytrec_eval_memory_search(query, namespace=self.namespace, k=k)


__all__ = [
    "is_pytrec_eval_available",
    "pytrec_eval_get_info",
    "pytrec_eval_evaluate",
    "pytrec_eval_memory_add",
    "pytrec_eval_memory_search",
    "pytrec_eval_record_output",
    "get_pytrec_eval_integration",
]

_logger.debug("pytrec_eval integration loaded")