"""OpenTreeOfLife/opentree integration for OKTIMAS.

OpenTreeOfLife/opentree (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenTreeOfLife/opentree

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENTREEOFLIFE_OPENTREE_URL',)
_OPENTREEOFLIFE_OPENTREE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENTREEOFLIFE_OPENTREE_ENDPOINT = _val
        break
_OPENTREEOFLIFE_OPENTREE_AVAILABLE = bool(_OPENTREEOFLIFE_OPENTREE_ENDPOINT)
_OPENTREEOFLIFE_OPENTREE_IMPORT_ERROR = None if _OPENTREEOFLIFE_OPENTREE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenTreeOfLife/opentree adapter"
)


_logger = logging.getLogger("oktimas.opentreeoflife_opentree")


def is_opentreeoflife_opentree_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENTREEOFLIFE_OPENTREE_AVAILABLE


def opentreeoflife_opentree_memory_add(text: str, namespace: str = "opentreeoflife_opentree") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenTreeOfLife/opentree namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opentreeoflife_opentree_memory_search(query: str, namespace: str = "opentreeoflife_opentree", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenTreeOfLife/opentree notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opentreeoflife_opentree_get_info() -> dict:
    """Return OpenTreeOfLife/opentree integration info for discovery/registry."""
    return {
        "name": "OpenTreeOfLife/opentree",
        "repo": "https://github.com/OpenTreeOfLife/opentree",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENTREEOFLIFE_OPENTREE_AVAILABLE,
        "load_error": _OPENTREEOFLIFE_OPENTREE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opentreeoflife_opentree_available",
            "opentreeoflife_opentree_memory_add",
            "opentreeoflife_opentree_memory_search",
        ],
    }


__all__ = [
    "is_opentreeoflife_opentree_available",
    "opentreeoflife_opentree_memory_add",
    "opentreeoflife_opentree_memory_search",
    "opentreeoflife_opentree_get_info",
]

if _OPENTREEOFLIFE_OPENTREE_AVAILABLE:
    _logger.info("OpenTreeOfLife/opentree adapter configured")
else:
    _logger.debug("OpenTreeOfLife/opentree adapter not configured")
