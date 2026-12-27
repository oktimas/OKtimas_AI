"""benchmarks integration for OKTIMAS.

benchmarks (NOASSERTION) [50] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/coval-ai/benchmarks

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BENCHMARKS_URL',)
_BENCHMARKS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BENCHMARKS_ENDPOINT = _val
        break
_BENCHMARKS_AVAILABLE = bool(_BENCHMARKS_ENDPOINT)
_BENCHMARKS_IMPORT_ERROR = None if _BENCHMARKS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the benchmarks adapter"
)


_logger = logging.getLogger("oktimas.benchmarks")


def is_benchmarks_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BENCHMARKS_AVAILABLE


def benchmarks_memory_add(text: str, namespace: str = "benchmarks") -> str:
    """Store a note in the OKTIMAS memory layer under the benchmarks namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def benchmarks_memory_search(query: str, namespace: str = "benchmarks", k: int = 3) -> list:
    """Search OKTIMAS memory for benchmarks notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def benchmarks_get_info() -> dict:
    """Return benchmarks integration info for discovery/registry."""
    return {
        "name": "benchmarks",
        "repo": "https://github.com/coval-ai/benchmarks",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _BENCHMARKS_AVAILABLE,
        "load_error": _BENCHMARKS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_benchmarks_available",
            "benchmarks_memory_add",
            "benchmarks_memory_search",
        ],
    }


__all__ = [
    "is_benchmarks_available",
    "benchmarks_memory_add",
    "benchmarks_memory_search",
    "benchmarks_get_info",
]

if _BENCHMARKS_AVAILABLE:
    _logger.info("benchmarks adapter configured")
else:
    _logger.debug("benchmarks adapter not configured")
