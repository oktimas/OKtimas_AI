"""ClawBench integration for OKTIMAS.

ClawBench (Apache-2.0) [139] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TIGER-AI-Lab/ClawBench

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLAWBENCH_URL',)
_CLAWBENCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLAWBENCH_ENDPOINT = _val
        break
_CLAWBENCH_AVAILABLE = bool(_CLAWBENCH_ENDPOINT)
_CLAWBENCH_IMPORT_ERROR = None if _CLAWBENCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ClawBench adapter"
)


_logger = logging.getLogger("oktimas.clawbench")


def is_clawbench_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLAWBENCH_AVAILABLE


def clawbench_memory_add(text: str, namespace: str = "clawbench") -> str:
    """Store a note in the OKTIMAS memory layer under the ClawBench namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def clawbench_memory_search(query: str, namespace: str = "clawbench", k: int = 3) -> list:
    """Search OKTIMAS memory for ClawBench notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def clawbench_get_info() -> dict:
    """Return ClawBench integration info for discovery/registry."""
    return {
        "name": "ClawBench",
        "repo": "https://github.com/TIGER-AI-Lab/ClawBench",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _CLAWBENCH_AVAILABLE,
        "load_error": _CLAWBENCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_clawbench_available",
            "clawbench_memory_add",
            "clawbench_memory_search",
        ],
    }


__all__ = [
    "is_clawbench_available",
    "clawbench_memory_add",
    "clawbench_memory_search",
    "clawbench_get_info",
]

if _CLAWBENCH_AVAILABLE:
    _logger.info("ClawBench adapter configured")
else:
    _logger.debug("ClawBench adapter not configured")
