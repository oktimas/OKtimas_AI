"""Insomnia integration for OKTIMAS.

Insomnia (unverified) [538] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Kong/insomnia

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_INSOMNIA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INSOMNIA_ENDPOINT = _val
        break
_INSOMNIA_AVAILABLE = bool(_INSOMNIA_ENDPOINT)
_INSOMNIA_IMPORT_ERROR = None if _INSOMNIA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Insomnia adapter"
)


_logger = logging.getLogger("oktimas.insomnia")


def is_insomnia_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INSOMNIA_AVAILABLE


def insomnia_memory_add(text: str, namespace: str = "insomnia") -> str:
    """Store a note in the OKTIMAS memory layer under the Insomnia namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def insomnia_memory_search(query: str, namespace: str = "insomnia", k: int = 3) -> list:
    """Search OKTIMAS memory for Insomnia notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def insomnia_get_info() -> dict:
    """Return Insomnia integration info for discovery/registry."""
    return {
        "name": "Insomnia",
        "repo": "https://github.com/Kong/insomnia",
        "license": "unverified",
        "kind": "adapter",
        "available": _INSOMNIA_AVAILABLE,
        "load_error": _INSOMNIA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_insomnia_available",
            "insomnia_memory_add",
            "insomnia_memory_search",
        ],
    }


__all__ = [
    "is_insomnia_available",
    "insomnia_memory_add",
    "insomnia_memory_search",
    "insomnia_get_info",
]

if _INSOMNIA_AVAILABLE:
    _logger.info("Insomnia adapter configured")
else:
    _logger.debug("Insomnia adapter not configured")
