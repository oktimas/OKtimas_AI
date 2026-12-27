"""Papercups integration for OKTIMAS.

Papercups (unverified) [688] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/papercups-io/papercups

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_PAPERCUPS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PAPERCUPS_ENDPOINT = _val
        break
_PAPERCUPS_AVAILABLE = bool(_PAPERCUPS_ENDPOINT)
_PAPERCUPS_IMPORT_ERROR = None if _PAPERCUPS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Papercups adapter"
)


_logger = logging.getLogger("oktimas.papercups")


def is_papercups_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PAPERCUPS_AVAILABLE


def papercups_memory_add(text: str, namespace: str = "papercups") -> str:
    """Store a note in the OKTIMAS memory layer under the Papercups namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def papercups_memory_search(query: str, namespace: str = "papercups", k: int = 3) -> list:
    """Search OKTIMAS memory for Papercups notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def papercups_get_info() -> dict:
    """Return Papercups integration info for discovery/registry."""
    return {
        "name": "Papercups",
        "repo": "https://github.com/papercups-io/papercups",
        "license": "unverified",
        "kind": "adapter",
        "available": _PAPERCUPS_AVAILABLE,
        "load_error": _PAPERCUPS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_papercups_available",
            "papercups_memory_add",
            "papercups_memory_search",
        ],
    }


__all__ = [
    "is_papercups_available",
    "papercups_memory_add",
    "papercups_memory_search",
    "papercups_get_info",
]

if _PAPERCUPS_AVAILABLE:
    _logger.info("Papercups adapter configured")
else:
    _logger.debug("Papercups adapter not configured")
