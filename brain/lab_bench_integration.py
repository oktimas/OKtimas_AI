"""LAB-Bench integration for OKTIMAS.

LAB-Bench (unverified) [1030] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Future-House/LAB-Bench

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_LAB_BENCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LAB_BENCH_ENDPOINT = _val
        break
_LAB_BENCH_AVAILABLE = bool(_LAB_BENCH_ENDPOINT)
_LAB_BENCH_IMPORT_ERROR = None if _LAB_BENCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LAB-Bench adapter"
)


_logger = logging.getLogger("oktimas.lab_bench")


def is_lab_bench_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LAB_BENCH_AVAILABLE


def lab_bench_memory_add(text: str, namespace: str = "lab_bench") -> str:
    """Store a note in the OKTIMAS memory layer under the LAB-Bench namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lab_bench_memory_search(query: str, namespace: str = "lab_bench", k: int = 3) -> list:
    """Search OKTIMAS memory for LAB-Bench notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lab_bench_get_info() -> dict:
    """Return LAB-Bench integration info for discovery/registry."""
    return {
        "name": "LAB-Bench",
        "repo": "https://github.com/Future-House/LAB-Bench",
        "license": "unverified",
        "kind": "adapter",
        "available": _LAB_BENCH_AVAILABLE,
        "load_error": _LAB_BENCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lab_bench_available",
            "lab_bench_memory_add",
            "lab_bench_memory_search",
        ],
    }


__all__ = [
    "is_lab_bench_available",
    "lab_bench_memory_add",
    "lab_bench_memory_search",
    "lab_bench_get_info",
]

if _LAB_BENCH_AVAILABLE:
    _logger.info("LAB-Bench adapter configured")
else:
    _logger.debug("LAB-Bench adapter not configured")
