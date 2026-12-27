"""OpenTripPlanner integration for OKTIMAS.

OpenTripPlanner (unverified) [774] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/opentripplanner/OpenTripPlanner

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENTRIPPLANNER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENTRIPPLANNER_ENDPOINT = _val
        break
_OPENTRIPPLANNER_AVAILABLE = bool(_OPENTRIPPLANNER_ENDPOINT)
_OPENTRIPPLANNER_IMPORT_ERROR = None if _OPENTRIPPLANNER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenTripPlanner adapter"
)


_logger = logging.getLogger("oktimas.opentripplanner")


def is_opentripplanner_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENTRIPPLANNER_AVAILABLE


def opentripplanner_memory_add(text: str, namespace: str = "opentripplanner") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenTripPlanner namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opentripplanner_memory_search(query: str, namespace: str = "opentripplanner", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenTripPlanner notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opentripplanner_get_info() -> dict:
    """Return OpenTripPlanner integration info for discovery/registry."""
    return {
        "name": "OpenTripPlanner",
        "repo": "https://github.com/opentripplanner/OpenTripPlanner",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENTRIPPLANNER_AVAILABLE,
        "load_error": _OPENTRIPPLANNER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opentripplanner_available",
            "opentripplanner_memory_add",
            "opentripplanner_memory_search",
        ],
    }


__all__ = [
    "is_opentripplanner_available",
    "opentripplanner_memory_add",
    "opentripplanner_memory_search",
    "opentripplanner_get_info",
]

if _OPENTRIPPLANNER_AVAILABLE:
    _logger.info("OpenTripPlanner adapter configured")
else:
    _logger.debug("OpenTripPlanner adapter not configured")
