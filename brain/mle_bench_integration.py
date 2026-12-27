"""MLE-bench integration for OKTIMAS.

MLE-bench (MIT) [B210] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openai/mle-bench

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MLE_BENCH_DIR',)
_MLE_BENCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MLE_BENCH_ENDPOINT = _val
        break
_MLE_BENCH_AVAILABLE = bool(_MLE_BENCH_ENDPOINT)
_MLE_BENCH_IMPORT_ERROR = None if _MLE_BENCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MLE-bench adapter"
)


_logger = logging.getLogger("oktimas.mle_bench")


def is_mle_bench_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MLE_BENCH_AVAILABLE


def mle_bench_memory_add(text: str, namespace: str = "mle_bench") -> str:
    """Store a note in the OKTIMAS memory layer under the MLE-bench namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mle_bench_memory_search(query: str, namespace: str = "mle_bench", k: int = 3) -> list:
    """Search OKTIMAS memory for MLE-bench notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mle_bench_get_info() -> dict:
    """Return MLE-bench integration info for discovery/registry."""
    return {
        "name": "MLE-bench",
        "repo": "https://github.com/openai/mle-bench",
        "license": "MIT",
        "kind": "adapter",
        "available": _MLE_BENCH_AVAILABLE,
        "load_error": _MLE_BENCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mle_bench_available",
            "mle_bench_memory_add",
            "mle_bench_memory_search",
        ],
    }


__all__ = [
    "is_mle_bench_available",
    "mle_bench_memory_add",
    "mle_bench_memory_search",
    "mle_bench_get_info",
]

if _MLE_BENCH_AVAILABLE:
    _logger.info("MLE-bench adapter configured")
else:
    _logger.debug("MLE-bench adapter not configured")
