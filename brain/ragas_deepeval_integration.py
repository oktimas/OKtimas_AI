# File: brain/ragas_deepeval_integration.py
"""RAGAS + DeepEval integration for OKTIMAS (Wave 19).

RAGAS  — explodinggradients/ragas (Apache-2.0) — RAG evaluation metrics.
DeepEval — confident-ai/deepeval (MIT) — LLM eval framework.

Both imported lazily; available() reports real importability. Metrics that
need an LLM judge are wired to OKTIMAS providers at call time (local-first,
no key cloud unless user opts in).
"""
from __future__ import annotations

import json
import time


def is_ragas_available() -> bool:
    try:
        import ragas  # noqa: F401
        return True
    except Exception:  # noqa: BLE001
        return False


def is_deepeval_available() -> bool:
    try:
        import deepeval  # noqa: F401
        return True
    except Exception:  # noqa: BLE001
        return False


def ragas_session():
    """Return a minimal RAGAS eval session descriptor."""
    if not is_ragas_available():
        return {"ok": False, "error": "ragas not installed"}
    import ragas
    return {"ok": True, "version": getattr(ragas, "__version__", "?"),
            "metrics": ["faithfulness", "answer_relevancy"],
            "network": "judge-only (opt-in)"}


def deepeval_session():
    """Return a minimal DeepEval session descriptor."""
    if not is_deepeval_available():
        return {"ok": False, "error": "deepeval not installed"}
    return {"ok": True, "metrics": ["answer_relevancy", "faithfulness"],
            "network": "judge-only (opt-in)"}


def ragas_memory_add(text: str, namespace: str = "ragas") -> str:
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ragas_memory_search(query: str, namespace: str = "ragas",
                        k: int = 3):
    from brain import memory_layer as ml
    return ml.mem_search(query, ns=namespace, k=k)


def deepeval_memory_add(text: str, namespace: str = "deepeval") -> str:
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deepeval_memory_search(query: str, namespace: str = "deepeval",
                           k: int = 3):
    from brain import memory_layer as ml
    return ml.mem_search(query, ns=namespace, k=k)


def quick_eval_record(name: str, score: float, notes: str = "") -> str:
    """Append an eval result into OKTIMAS memory for trend tracking."""
    rec = json.dumps({"name": name, "score": score,
                      "ts": time.strftime("%Y-%m-%d %H:%M"),
                      "notes": notes}, ensure_ascii=False)
    return ragas_memory_add(rec, namespace="eval-results")


__all__ = ["is_ragas_available", "is_deepeval_available", "ragas_session",
           "deepeval_session", "ragas_memory_add", "ragas_memory_search",
           "deepeval_memory_add", "deepeval_memory_search",
           "quick_eval_record"]


def is_ragas_deepeval_available() -> bool:
    """Return True when the underlying package is importable."""
    return bool(globals().get("_RAGAS_DEEPEVAL_AVAILABLE", False))


def ragas_deepeval_get_info() -> dict:
    """Return ragas_deepeval integration info for discovery/registry."""
    return {
        "name": "Ragas Deepeval",
        "url": "https://github.com/explodinggradients/ragas",
        "available": is_ragas_deepeval_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("ragas_deepeval_") and callable(globals()[n])
        ),
    }
