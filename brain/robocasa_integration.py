"""RoboCasa integration for OKTIMAS.

RoboCasa (unverified) [527] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/robocasa/robocasa

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ROBOCASA_URL',)
_ROBOCASA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ROBOCASA_ENDPOINT = _val
        break
_ROBOCASA_AVAILABLE = bool(_ROBOCASA_ENDPOINT)
_ROBOCASA_IMPORT_ERROR = None if _ROBOCASA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RoboCasa adapter"
)


_logger = logging.getLogger("oktimas.robocasa")


def is_robocasa_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ROBOCASA_AVAILABLE


def robocasa_memory_add(text: str, namespace: str = "robocasa") -> str:
    """Store a note in the OKTIMAS memory layer under the RoboCasa namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def robocasa_memory_search(query: str, namespace: str = "robocasa", k: int = 3) -> list:
    """Search OKTIMAS memory for RoboCasa notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def robocasa_get_info() -> dict:
    """Return RoboCasa integration info for discovery/registry."""
    return {
        "name": "RoboCasa",
        "repo": "https://github.com/robocasa/robocasa",
        "license": "unverified",
        "kind": "adapter",
        "available": _ROBOCASA_AVAILABLE,
        "load_error": _ROBOCASA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_robocasa_available",
            "robocasa_memory_add",
            "robocasa_memory_search",
        ],
    }


__all__ = [
    "is_robocasa_available",
    "robocasa_memory_add",
    "robocasa_memory_search",
    "robocasa_get_info",
]

if _ROBOCASA_AVAILABLE:
    _logger.info("RoboCasa adapter configured")
else:
    _logger.debug("RoboCasa adapter not configured")
