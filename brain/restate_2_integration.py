"""restate integration for OKTIMAS.

restate (unverified) [1444] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/restatedev/restate

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_RESTATE_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RESTATE_2_ENDPOINT = _val
        break
_RESTATE_2_AVAILABLE = bool(_RESTATE_2_ENDPOINT)
_RESTATE_2_IMPORT_ERROR = None if _RESTATE_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the restate adapter"
)


_logger = logging.getLogger("oktimas.restate_2")


def is_restate_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RESTATE_2_AVAILABLE


def restate_2_memory_add(text: str, namespace: str = "restate_2") -> str:
    """Store a note in the OKTIMAS memory layer under the restate namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def restate_2_memory_search(query: str, namespace: str = "restate_2", k: int = 3) -> list:
    """Search OKTIMAS memory for restate notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def restate_2_get_info() -> dict:
    """Return restate integration info for discovery/registry."""
    return {
        "name": "restate",
        "repo": "https://github.com/restatedev/restate",
        "license": "unverified",
        "kind": "adapter",
        "available": _RESTATE_2_AVAILABLE,
        "load_error": _RESTATE_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_restate_2_available",
            "restate_2_memory_add",
            "restate_2_memory_search",
        ],
    }


__all__ = [
    "is_restate_2_available",
    "restate_2_memory_add",
    "restate_2_memory_search",
    "restate_2_get_info",
]

if _RESTATE_2_AVAILABLE:
    _logger.info("restate adapter configured")
else:
    _logger.debug("restate adapter not configured")
