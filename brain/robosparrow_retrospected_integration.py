"""RoboSparrow/retrospected integration for OKTIMAS.

RoboSparrow/retrospected (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/RoboSparrow/retrospected

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ROBOSPARROW_RETROSPECTED_URL',)
_ROBOSPARROW_RETROSPECTED_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ROBOSPARROW_RETROSPECTED_ENDPOINT = _val
        break
_ROBOSPARROW_RETROSPECTED_AVAILABLE = bool(_ROBOSPARROW_RETROSPECTED_ENDPOINT)
_ROBOSPARROW_RETROSPECTED_IMPORT_ERROR = None if _ROBOSPARROW_RETROSPECTED_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RoboSparrow/retrospected adapter"
)


_logger = logging.getLogger("oktimas.robosparrow_retrospected")


def is_robosparrow_retrospected_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ROBOSPARROW_RETROSPECTED_AVAILABLE


def robosparrow_retrospected_memory_add(text: str, namespace: str = "robosparrow_retrospected") -> str:
    """Store a note in the OKTIMAS memory layer under the RoboSparrow/retrospected namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def robosparrow_retrospected_memory_search(query: str, namespace: str = "robosparrow_retrospected", k: int = 3) -> list:
    """Search OKTIMAS memory for RoboSparrow/retrospected notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def robosparrow_retrospected_get_info() -> dict:
    """Return RoboSparrow/retrospected integration info for discovery/registry."""
    return {
        "name": "RoboSparrow/retrospected",
        "repo": "https://github.com/RoboSparrow/retrospected",
        "license": "unverified",
        "kind": "adapter",
        "available": _ROBOSPARROW_RETROSPECTED_AVAILABLE,
        "load_error": _ROBOSPARROW_RETROSPECTED_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_robosparrow_retrospected_available",
            "robosparrow_retrospected_memory_add",
            "robosparrow_retrospected_memory_search",
        ],
    }


__all__ = [
    "is_robosparrow_retrospected_available",
    "robosparrow_retrospected_memory_add",
    "robosparrow_retrospected_memory_search",
    "robosparrow_retrospected_get_info",
]

if _ROBOSPARROW_RETROSPECTED_AVAILABLE:
    _logger.info("RoboSparrow/retrospected adapter configured")
else:
    _logger.debug("RoboSparrow/retrospected adapter not configured")
