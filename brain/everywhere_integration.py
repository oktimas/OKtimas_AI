"""Everywhere integration for OKTIMAS.

Everywhere (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Sylinko/Everywhere

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EVERYWHERE_URL',)
_EVERYWHERE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EVERYWHERE_ENDPOINT = _val
        break
_EVERYWHERE_AVAILABLE = bool(_EVERYWHERE_ENDPOINT)
_EVERYWHERE_IMPORT_ERROR = None if _EVERYWHERE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Everywhere adapter"
)


_logger = logging.getLogger("oktimas.everywhere")


def is_everywhere_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EVERYWHERE_AVAILABLE


def everywhere_memory_add(text: str, namespace: str = "everywhere") -> str:
    """Store a note in the OKTIMAS memory layer under the Everywhere namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def everywhere_memory_search(query: str, namespace: str = "everywhere", k: int = 3) -> list:
    """Search OKTIMAS memory for Everywhere notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def everywhere_get_info() -> dict:
    """Return Everywhere integration info for discovery/registry."""
    return {
        "name": "Everywhere",
        "repo": "https://github.com/Sylinko/Everywhere",
        "license": "unverified",
        "kind": "adapter",
        "available": _EVERYWHERE_AVAILABLE,
        "load_error": _EVERYWHERE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_everywhere_available",
            "everywhere_memory_add",
            "everywhere_memory_search",
        ],
    }


__all__ = [
    "is_everywhere_available",
    "everywhere_memory_add",
    "everywhere_memory_search",
    "everywhere_get_info",
]

if _EVERYWHERE_AVAILABLE:
    _logger.info("Everywhere adapter configured")
else:
    _logger.debug("Everywhere adapter not configured")
