"""plannotator integration for OKTIMAS.

plannotator (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/backnotprop/plannotator

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PLANNOTATOR_URL',)
_PLANNOTATOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PLANNOTATOR_ENDPOINT = _val
        break
_PLANNOTATOR_AVAILABLE = bool(_PLANNOTATOR_ENDPOINT)
_PLANNOTATOR_IMPORT_ERROR = None if _PLANNOTATOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the plannotator adapter"
)


_logger = logging.getLogger("oktimas.plannotator")


def is_plannotator_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PLANNOTATOR_AVAILABLE


def plannotator_memory_add(text: str, namespace: str = "plannotator") -> str:
    """Store a note in the OKTIMAS memory layer under the plannotator namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def plannotator_memory_search(query: str, namespace: str = "plannotator", k: int = 3) -> list:
    """Search OKTIMAS memory for plannotator notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def plannotator_get_info() -> dict:
    """Return plannotator integration info for discovery/registry."""
    return {
        "name": "plannotator",
        "repo": "https://github.com/backnotprop/plannotator",
        "license": "unverified",
        "kind": "adapter",
        "available": _PLANNOTATOR_AVAILABLE,
        "load_error": _PLANNOTATOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_plannotator_available",
            "plannotator_memory_add",
            "plannotator_memory_search",
        ],
    }


__all__ = [
    "is_plannotator_available",
    "plannotator_memory_add",
    "plannotator_memory_search",
    "plannotator_get_info",
]

if _PLANNOTATOR_AVAILABLE:
    _logger.info("plannotator adapter configured")
else:
    _logger.debug("plannotator adapter not configured")
