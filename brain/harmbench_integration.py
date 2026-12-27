"""HarmBench integration for OKTIMAS.

HarmBench (MIT) [B215] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/centerforaisafety/HarmBench

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HARMBENCH_DIR',)
_HARMBENCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HARMBENCH_ENDPOINT = _val
        break
_HARMBENCH_AVAILABLE = bool(_HARMBENCH_ENDPOINT)
_HARMBENCH_IMPORT_ERROR = None if _HARMBENCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the HarmBench adapter"
)


_logger = logging.getLogger("oktimas.harmbench")


def is_harmbench_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HARMBENCH_AVAILABLE


def harmbench_memory_add(text: str, namespace: str = "harmbench") -> str:
    """Store a note in the OKTIMAS memory layer under the HarmBench namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def harmbench_memory_search(query: str, namespace: str = "harmbench", k: int = 3) -> list:
    """Search OKTIMAS memory for HarmBench notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def harmbench_get_info() -> dict:
    """Return HarmBench integration info for discovery/registry."""
    return {
        "name": "HarmBench",
        "repo": "https://github.com/centerforaisafety/HarmBench",
        "license": "MIT",
        "kind": "adapter",
        "available": _HARMBENCH_AVAILABLE,
        "load_error": _HARMBENCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_harmbench_available",
            "harmbench_memory_add",
            "harmbench_memory_search",
        ],
    }


__all__ = [
    "is_harmbench_available",
    "harmbench_memory_add",
    "harmbench_memory_search",
    "harmbench_get_info",
]

if _HARMBENCH_AVAILABLE:
    _logger.info("HarmBench adapter configured")
else:
    _logger.debug("HarmBench adapter not configured")
