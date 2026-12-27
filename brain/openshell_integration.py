"""openshell integration for OKTIMAS.

openshell (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ai-openshell/openshell

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENSHELL_URL',)
_OPENSHELL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENSHELL_ENDPOINT = _val
        break
_OPENSHELL_AVAILABLE = bool(_OPENSHELL_ENDPOINT)
_OPENSHELL_IMPORT_ERROR = None if _OPENSHELL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openshell adapter"
)


_logger = logging.getLogger("oktimas.openshell")


def is_openshell_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENSHELL_AVAILABLE


def openshell_memory_add(text: str, namespace: str = "openshell") -> str:
    """Store a note in the OKTIMAS memory layer under the openshell namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openshell_memory_search(query: str, namespace: str = "openshell", k: int = 3) -> list:
    """Search OKTIMAS memory for openshell notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openshell_get_info() -> dict:
    """Return openshell integration info for discovery/registry."""
    return {
        "name": "openshell",
        "repo": "https://github.com/ai-openshell/openshell",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENSHELL_AVAILABLE,
        "load_error": _OPENSHELL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openshell_available",
            "openshell_memory_add",
            "openshell_memory_search",
        ],
    }


__all__ = [
    "is_openshell_available",
    "openshell_memory_add",
    "openshell_memory_search",
    "openshell_get_info",
]

if _OPENSHELL_AVAILABLE:
    _logger.info("openshell adapter configured")
else:
    _logger.debug("openshell adapter not configured")
