"""Reaction Commerce integration for OKTIMAS.

Reaction Commerce (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/reactioncommerce/reaction

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REACTION_COMMERCE_URL',)
_REACTION_COMMERCE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REACTION_COMMERCE_ENDPOINT = _val
        break
_REACTION_COMMERCE_AVAILABLE = bool(_REACTION_COMMERCE_ENDPOINT)
_REACTION_COMMERCE_IMPORT_ERROR = None if _REACTION_COMMERCE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Reaction Commerce adapter"
)


_logger = logging.getLogger("oktimas.reaction_commerce")


def is_reaction_commerce_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REACTION_COMMERCE_AVAILABLE


def reaction_commerce_memory_add(text: str, namespace: str = "reaction_commerce") -> str:
    """Store a note in the OKTIMAS memory layer under the Reaction Commerce namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def reaction_commerce_memory_search(query: str, namespace: str = "reaction_commerce", k: int = 3) -> list:
    """Search OKTIMAS memory for Reaction Commerce notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def reaction_commerce_get_info() -> dict:
    """Return Reaction Commerce integration info for discovery/registry."""
    return {
        "name": "Reaction Commerce",
        "repo": "https://github.com/reactioncommerce/reaction",
        "license": "unverified",
        "kind": "adapter",
        "available": _REACTION_COMMERCE_AVAILABLE,
        "load_error": _REACTION_COMMERCE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_reaction_commerce_available",
            "reaction_commerce_memory_add",
            "reaction_commerce_memory_search",
        ],
    }


__all__ = [
    "is_reaction_commerce_available",
    "reaction_commerce_memory_add",
    "reaction_commerce_memory_search",
    "reaction_commerce_get_info",
]

if _REACTION_COMMERCE_AVAILABLE:
    _logger.info("Reaction Commerce adapter configured")
else:
    _logger.debug("Reaction Commerce adapter not configured")
