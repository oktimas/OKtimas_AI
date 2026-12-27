"""RLBench integration for OKTIMAS.

Robot manipulation benchmark.
https://github.com/stepjam/RLBench

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RLBENCH_DIR',)
_RLBENCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RLBENCH_ENDPOINT = _val
        break
_RLBENCH_AVAILABLE = bool(_RLBENCH_ENDPOINT)
_RLBENCH_IMPORT_ERROR = None if _RLBENCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RLBench adapter"
)


_logger = logging.getLogger("oktimas.rlbench")


def is_rlbench_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RLBENCH_AVAILABLE


def rlbench_memory_add(text: str, namespace: str = "rlbench") -> str:
    """Store a note in the OKTIMAS memory layer under the RLBench namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rlbench_memory_search(query: str, namespace: str = "rlbench", k: int = 3) -> list:
    """Search OKTIMAS memory for RLBench notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rlbench_get_info() -> dict:
    """Return RLBench integration info for discovery/registry."""
    return {
        "name": "RLBench",
        "repo": "https://github.com/stepjam/RLBench",
        "license": "unverified",
        "kind": "adapter",
        "available": _RLBENCH_AVAILABLE,
        "load_error": _RLBENCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rlbench_available",
            "rlbench_memory_add",
            "rlbench_memory_search",
        ],
    }


__all__ = [
    "is_rlbench_available",
    "rlbench_memory_add",
    "rlbench_memory_search",
    "rlbench_get_info",
]

if _RLBENCH_AVAILABLE:
    _logger.info("RLBench adapter configured")
else:
    _logger.debug("RLBench adapter not configured")
