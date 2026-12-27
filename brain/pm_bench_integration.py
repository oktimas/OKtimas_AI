"""PM-Bench integration for OKTIMAS.

PM-Bench (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/genglinliu/pmbench

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PM_BENCH_URL',)
_PM_BENCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PM_BENCH_ENDPOINT = _val
        break
_PM_BENCH_AVAILABLE = bool(_PM_BENCH_ENDPOINT)
_PM_BENCH_IMPORT_ERROR = None if _PM_BENCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PM-Bench adapter"
)


_logger = logging.getLogger("oktimas.pm_bench")


def is_pm_bench_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PM_BENCH_AVAILABLE


def pm_bench_memory_add(text: str, namespace: str = "pm_bench") -> str:
    """Store a note in the OKTIMAS memory layer under the PM-Bench namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pm_bench_memory_search(query: str, namespace: str = "pm_bench", k: int = 3) -> list:
    """Search OKTIMAS memory for PM-Bench notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pm_bench_get_info() -> dict:
    """Return PM-Bench integration info for discovery/registry."""
    return {
        "name": "PM-Bench",
        "repo": "https://github.com/genglinliu/pmbench",
        "license": "unverified",
        "kind": "adapter",
        "available": _PM_BENCH_AVAILABLE,
        "load_error": _PM_BENCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pm_bench_available",
            "pm_bench_memory_add",
            "pm_bench_memory_search",
        ],
    }


__all__ = [
    "is_pm_bench_available",
    "pm_bench_memory_add",
    "pm_bench_memory_search",
    "pm_bench_get_info",
]

if _PM_BENCH_AVAILABLE:
    _logger.info("PM-Bench adapter configured")
else:
    _logger.debug("PM-Bench adapter not configured")
