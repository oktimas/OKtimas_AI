"""delta integration for OKTIMAS.

delta (unverified) [1385] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/delta-io/delta

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DELTA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DELTA_ENDPOINT = _val
        break
_DELTA_AVAILABLE = bool(_DELTA_ENDPOINT)
_DELTA_IMPORT_ERROR = None if _DELTA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the delta adapter"
)


_logger = logging.getLogger("oktimas.delta")


def is_delta_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DELTA_AVAILABLE


def delta_memory_add(text: str, namespace: str = "delta") -> str:
    """Store a note in the OKTIMAS memory layer under the delta namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def delta_memory_search(query: str, namespace: str = "delta", k: int = 3) -> list:
    """Search OKTIMAS memory for delta notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def delta_get_info() -> dict:
    """Return delta integration info for discovery/registry."""
    return {
        "name": "delta",
        "repo": "https://github.com/delta-io/delta",
        "license": "unverified",
        "kind": "adapter",
        "available": _DELTA_AVAILABLE,
        "load_error": _DELTA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_delta_available",
            "delta_memory_add",
            "delta_memory_search",
        ],
    }


__all__ = [
    "is_delta_available",
    "delta_memory_add",
    "delta_memory_search",
    "delta_get_info",
]

if _DELTA_AVAILABLE:
    _logger.info("delta adapter configured")
else:
    _logger.debug("delta adapter not configured")
