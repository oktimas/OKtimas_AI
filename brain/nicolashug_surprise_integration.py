"""NicolasHug/Surprise integration for OKTIMAS.

NicolasHug/Surprise (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NicolasHug/Surprise

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NICOLASHUG_SURPRISE_URL',)
_NICOLASHUG_SURPRISE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NICOLASHUG_SURPRISE_ENDPOINT = _val
        break
_NICOLASHUG_SURPRISE_AVAILABLE = bool(_NICOLASHUG_SURPRISE_ENDPOINT)
_NICOLASHUG_SURPRISE_IMPORT_ERROR = None if _NICOLASHUG_SURPRISE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NicolasHug/Surprise adapter"
)


_logger = logging.getLogger("oktimas.nicolashug_surprise")


def is_nicolashug_surprise_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NICOLASHUG_SURPRISE_AVAILABLE


def nicolashug_surprise_memory_add(text: str, namespace: str = "nicolashug_surprise") -> str:
    """Store a note in the OKTIMAS memory layer under the NicolasHug/Surprise namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nicolashug_surprise_memory_search(query: str, namespace: str = "nicolashug_surprise", k: int = 3) -> list:
    """Search OKTIMAS memory for NicolasHug/Surprise notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nicolashug_surprise_get_info() -> dict:
    """Return NicolasHug/Surprise integration info for discovery/registry."""
    return {
        "name": "NicolasHug/Surprise",
        "repo": "https://github.com/NicolasHug/Surprise",
        "license": "unverified",
        "kind": "adapter",
        "available": _NICOLASHUG_SURPRISE_AVAILABLE,
        "load_error": _NICOLASHUG_SURPRISE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nicolashug_surprise_available",
            "nicolashug_surprise_memory_add",
            "nicolashug_surprise_memory_search",
        ],
    }


__all__ = [
    "is_nicolashug_surprise_available",
    "nicolashug_surprise_memory_add",
    "nicolashug_surprise_memory_search",
    "nicolashug_surprise_get_info",
]

if _NICOLASHUG_SURPRISE_AVAILABLE:
    _logger.info("NicolasHug/Surprise adapter configured")
else:
    _logger.debug("NicolasHug/Surprise adapter not configured")
