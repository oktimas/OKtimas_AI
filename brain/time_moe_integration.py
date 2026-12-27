"""Time-MoE integration for OKTIMAS.

Time-MoE (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/time-moe/time-moe

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TIME_MOE_URL',)
_TIME_MOE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TIME_MOE_ENDPOINT = _val
        break
_TIME_MOE_AVAILABLE = bool(_TIME_MOE_ENDPOINT)
_TIME_MOE_IMPORT_ERROR = None if _TIME_MOE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Time-MoE adapter"
)


_logger = logging.getLogger("oktimas.time_moe")


def is_time_moe_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TIME_MOE_AVAILABLE


def time_moe_memory_add(text: str, namespace: str = "time_moe") -> str:
    """Store a note in the OKTIMAS memory layer under the Time-MoE namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def time_moe_memory_search(query: str, namespace: str = "time_moe", k: int = 3) -> list:
    """Search OKTIMAS memory for Time-MoE notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def time_moe_get_info() -> dict:
    """Return Time-MoE integration info for discovery/registry."""
    return {
        "name": "Time-MoE",
        "repo": "https://github.com/time-moe/time-moe",
        "license": "unverified",
        "kind": "adapter",
        "available": _TIME_MOE_AVAILABLE,
        "load_error": _TIME_MOE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_time_moe_available",
            "time_moe_memory_add",
            "time_moe_memory_search",
        ],
    }


__all__ = [
    "is_time_moe_available",
    "time_moe_memory_add",
    "time_moe_memory_search",
    "time_moe_get_info",
]

if _TIME_MOE_AVAILABLE:
    _logger.info("Time-MoE adapter configured")
else:
    _logger.debug("Time-MoE adapter not configured")
