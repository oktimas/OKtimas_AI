"""RoboFlamingo integration for OKTIMAS.

RoboFlamingo (unverified) [524] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/RoboFlamingo/RoboFlamingo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ROBOFLAMINGO_URL',)
_ROBOFLAMINGO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ROBOFLAMINGO_ENDPOINT = _val
        break
_ROBOFLAMINGO_AVAILABLE = bool(_ROBOFLAMINGO_ENDPOINT)
_ROBOFLAMINGO_IMPORT_ERROR = None if _ROBOFLAMINGO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RoboFlamingo adapter"
)


_logger = logging.getLogger("oktimas.roboflamingo")


def is_roboflamingo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ROBOFLAMINGO_AVAILABLE


def roboflamingo_memory_add(text: str, namespace: str = "roboflamingo") -> str:
    """Store a note in the OKTIMAS memory layer under the RoboFlamingo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def roboflamingo_memory_search(query: str, namespace: str = "roboflamingo", k: int = 3) -> list:
    """Search OKTIMAS memory for RoboFlamingo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def roboflamingo_get_info() -> dict:
    """Return RoboFlamingo integration info for discovery/registry."""
    return {
        "name": "RoboFlamingo",
        "repo": "https://github.com/RoboFlamingo/RoboFlamingo",
        "license": "unverified",
        "kind": "adapter",
        "available": _ROBOFLAMINGO_AVAILABLE,
        "load_error": _ROBOFLAMINGO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_roboflamingo_available",
            "roboflamingo_memory_add",
            "roboflamingo_memory_search",
        ],
    }


__all__ = [
    "is_roboflamingo_available",
    "roboflamingo_memory_add",
    "roboflamingo_memory_search",
    "roboflamingo_get_info",
]

if _ROBOFLAMINGO_AVAILABLE:
    _logger.info("RoboFlamingo adapter configured")
else:
    _logger.debug("RoboFlamingo adapter not configured")
