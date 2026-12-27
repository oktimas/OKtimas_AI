"""Motia integration for OKTIMAS.

Motia (unverified) [286] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/iii-hq/iii

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MOTIA_URL',)
_MOTIA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOTIA_ENDPOINT = _val
        break
_MOTIA_AVAILABLE = bool(_MOTIA_ENDPOINT)
_MOTIA_IMPORT_ERROR = None if _MOTIA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Motia adapter"
)


_logger = logging.getLogger("oktimas.motia")


def is_motia_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOTIA_AVAILABLE


def motia_memory_add(text: str, namespace: str = "motia") -> str:
    """Store a note in the OKTIMAS memory layer under the Motia namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def motia_memory_search(query: str, namespace: str = "motia", k: int = 3) -> list:
    """Search OKTIMAS memory for Motia notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def motia_get_info() -> dict:
    """Return Motia integration info for discovery/registry."""
    return {
        "name": "Motia",
        "repo": "https://github.com/iii-hq/iii",
        "license": "unverified",
        "kind": "adapter",
        "available": _MOTIA_AVAILABLE,
        "load_error": _MOTIA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_motia_available",
            "motia_memory_add",
            "motia_memory_search",
        ],
    }


__all__ = [
    "is_motia_available",
    "motia_memory_add",
    "motia_memory_search",
    "motia_get_info",
]

if _MOTIA_AVAILABLE:
    _logger.info("Motia adapter configured")
else:
    _logger.debug("Motia adapter not configured")
