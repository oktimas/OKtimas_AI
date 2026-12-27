"""ML-Bench integration for OKTIMAS.

ML-Bench (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gersteinlab/ml-bench

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ML_BENCH_URL',)
_ML_BENCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ML_BENCH_ENDPOINT = _val
        break
_ML_BENCH_AVAILABLE = bool(_ML_BENCH_ENDPOINT)
_ML_BENCH_IMPORT_ERROR = None if _ML_BENCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ML-Bench adapter"
)


_logger = logging.getLogger("oktimas.ml_bench")


def is_ml_bench_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ML_BENCH_AVAILABLE


def ml_bench_memory_add(text: str, namespace: str = "ml_bench") -> str:
    """Store a note in the OKTIMAS memory layer under the ML-Bench namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ml_bench_memory_search(query: str, namespace: str = "ml_bench", k: int = 3) -> list:
    """Search OKTIMAS memory for ML-Bench notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ml_bench_get_info() -> dict:
    """Return ML-Bench integration info for discovery/registry."""
    return {
        "name": "ML-Bench",
        "repo": "https://github.com/gersteinlab/ml-bench",
        "license": "unverified",
        "kind": "adapter",
        "available": _ML_BENCH_AVAILABLE,
        "load_error": _ML_BENCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ml_bench_available",
            "ml_bench_memory_add",
            "ml_bench_memory_search",
        ],
    }


__all__ = [
    "is_ml_bench_available",
    "ml_bench_memory_add",
    "ml_bench_memory_search",
    "ml_bench_get_info",
]

if _ML_BENCH_AVAILABLE:
    _logger.info("ML-Bench adapter configured")
else:
    _logger.debug("ML-Bench adapter not configured")
