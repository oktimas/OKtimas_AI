"""mealie integration for OKTIMAS.

mealie (unverified) [1421] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mealie-recipes/mealie

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MEALIE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEALIE_ENDPOINT = _val
        break
_MEALIE_AVAILABLE = bool(_MEALIE_ENDPOINT)
_MEALIE_IMPORT_ERROR = None if _MEALIE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mealie adapter"
)


_logger = logging.getLogger("oktimas.mealie")


def is_mealie_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEALIE_AVAILABLE


def mealie_memory_add(text: str, namespace: str = "mealie") -> str:
    """Store a note in the OKTIMAS memory layer under the mealie namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mealie_memory_search(query: str, namespace: str = "mealie", k: int = 3) -> list:
    """Search OKTIMAS memory for mealie notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mealie_get_info() -> dict:
    """Return mealie integration info for discovery/registry."""
    return {
        "name": "mealie",
        "repo": "https://github.com/mealie-recipes/mealie",
        "license": "unverified",
        "kind": "adapter",
        "available": _MEALIE_AVAILABLE,
        "load_error": _MEALIE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mealie_available",
            "mealie_memory_add",
            "mealie_memory_search",
        ],
    }


__all__ = [
    "is_mealie_available",
    "mealie_memory_add",
    "mealie_memory_search",
    "mealie_get_info",
]

if _MEALIE_AVAILABLE:
    _logger.info("mealie adapter configured")
else:
    _logger.debug("mealie adapter not configured")
