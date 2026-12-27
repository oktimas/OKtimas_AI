"""inkos integration for OKTIMAS.

inkos (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/narcooo/inkos

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('INKOS_URL',)
_INKOS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INKOS_ENDPOINT = _val
        break
_INKOS_AVAILABLE = bool(_INKOS_ENDPOINT)
_INKOS_IMPORT_ERROR = None if _INKOS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the inkos adapter"
)


_logger = logging.getLogger("oktimas.inkos")


def is_inkos_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INKOS_AVAILABLE


def inkos_memory_add(text: str, namespace: str = "inkos") -> str:
    """Store a note in the OKTIMAS memory layer under the inkos namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def inkos_memory_search(query: str, namespace: str = "inkos", k: int = 3) -> list:
    """Search OKTIMAS memory for inkos notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def inkos_get_info() -> dict:
    """Return inkos integration info for discovery/registry."""
    return {
        "name": "inkos",
        "repo": "https://github.com/narcooo/inkos",
        "license": "unverified",
        "kind": "adapter",
        "available": _INKOS_AVAILABLE,
        "load_error": _INKOS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_inkos_available",
            "inkos_memory_add",
            "inkos_memory_search",
        ],
    }


__all__ = [
    "is_inkos_available",
    "inkos_memory_add",
    "inkos_memory_search",
    "inkos_get_info",
]

if _INKOS_AVAILABLE:
    _logger.info("inkos adapter configured")
else:
    _logger.debug("inkos adapter not configured")
