"""plankanban/planka integration for OKTIMAS.

plankanban/planka (license unverified) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/plankanban/planka

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PLANKANBAN_PLANKA_URL',)
_PLANKANBAN_PLANKA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PLANKANBAN_PLANKA_ENDPOINT = _val
        break
_PLANKANBAN_PLANKA_AVAILABLE = bool(_PLANKANBAN_PLANKA_ENDPOINT)
_PLANKANBAN_PLANKA_IMPORT_ERROR = None if _PLANKANBAN_PLANKA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the plankanban/planka adapter"
)


_logger = logging.getLogger("oktimas.plankanban_planka")


def is_plankanban_planka_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PLANKANBAN_PLANKA_AVAILABLE


def plankanban_planka_memory_add(text: str, namespace: str = "plankanban_planka") -> str:
    """Store a note in the OKTIMAS memory layer under the plankanban/planka namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def plankanban_planka_memory_search(query: str, namespace: str = "plankanban_planka", k: int = 3) -> list:
    """Search OKTIMAS memory for plankanban/planka notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def plankanban_planka_get_info() -> dict:
    """Return plankanban/planka integration info for discovery/registry."""
    return {
        "name": "plankanban/planka",
        "repo": "https://github.com/plankanban/planka",
        "license": "unverified",
        "kind": "adapter",
        "available": _PLANKANBAN_PLANKA_AVAILABLE,
        "load_error": _PLANKANBAN_PLANKA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_plankanban_planka_available",
            "plankanban_planka_memory_add",
            "plankanban_planka_memory_search",
        ],
    }


__all__ = [
    "is_plankanban_planka_available",
    "plankanban_planka_memory_add",
    "plankanban_planka_memory_search",
    "plankanban_planka_get_info",
]

if _PLANKANBAN_PLANKA_AVAILABLE:
    _logger.info("plankanban/planka adapter configured")
else:
    _logger.debug("plankanban/planka adapter not configured")
