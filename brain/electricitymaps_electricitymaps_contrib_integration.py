"""electricitymaps/electricitymaps-contrib integration for OKTIMAS.

electricitymaps/electricitymaps-contrib (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/electricitymaps/electricitymaps-contrib

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ELECTRICITYMAPS_ELECTRICITYMAPS_CONTRIB_URL',)
_ELECTRICITYMAPS_ELECTRICITYMAPS_CONTRIB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ELECTRICITYMAPS_ELECTRICITYMAPS_CONTRIB_ENDPOINT = _val
        break
_ELECTRICITYMAPS_ELECTRICITYMAPS_CONTRIB_AVAILABLE = bool(_ELECTRICITYMAPS_ELECTRICITYMAPS_CONTRIB_ENDPOINT)
_ELECTRICITYMAPS_ELECTRICITYMAPS_CONTRIB_IMPORT_ERROR = None if _ELECTRICITYMAPS_ELECTRICITYMAPS_CONTRIB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the electricitymaps/electricitymaps-contrib adapter"
)


_logger = logging.getLogger("oktimas.electricitymaps_electricitymaps_contrib")


def is_electricitymaps_electricitymaps_contrib_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ELECTRICITYMAPS_ELECTRICITYMAPS_CONTRIB_AVAILABLE


def electricitymaps_electricitymaps_contrib_memory_add(text: str, namespace: str = "electricitymaps_electricitymaps_contrib") -> str:
    """Store a note in the OKTIMAS memory layer under the electricitymaps/electricitymaps-contrib namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def electricitymaps_electricitymaps_contrib_memory_search(query: str, namespace: str = "electricitymaps_electricitymaps_contrib", k: int = 3) -> list:
    """Search OKTIMAS memory for electricitymaps/electricitymaps-contrib notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def electricitymaps_electricitymaps_contrib_get_info() -> dict:
    """Return electricitymaps/electricitymaps-contrib integration info for discovery/registry."""
    return {
        "name": "electricitymaps/electricitymaps-contrib",
        "repo": "https://github.com/electricitymaps/electricitymaps-contrib",
        "license": "unverified",
        "kind": "adapter",
        "available": _ELECTRICITYMAPS_ELECTRICITYMAPS_CONTRIB_AVAILABLE,
        "load_error": _ELECTRICITYMAPS_ELECTRICITYMAPS_CONTRIB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_electricitymaps_electricitymaps_contrib_available",
            "electricitymaps_electricitymaps_contrib_memory_add",
            "electricitymaps_electricitymaps_contrib_memory_search",
        ],
    }


__all__ = [
    "is_electricitymaps_electricitymaps_contrib_available",
    "electricitymaps_electricitymaps_contrib_memory_add",
    "electricitymaps_electricitymaps_contrib_memory_search",
    "electricitymaps_electricitymaps_contrib_get_info",
]

if _ELECTRICITYMAPS_ELECTRICITYMAPS_CONTRIB_AVAILABLE:
    _logger.info("electricitymaps/electricitymaps-contrib adapter configured")
else:
    _logger.debug("electricitymaps/electricitymaps-contrib adapter not configured")
