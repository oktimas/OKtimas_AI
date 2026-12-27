"""Lightdash integration for OKTIMAS.

Lightdash (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lightdash/lightdash

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIGHTDASH_URL',)
_LIGHTDASH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIGHTDASH_ENDPOINT = _val
        break
_LIGHTDASH_AVAILABLE = bool(_LIGHTDASH_ENDPOINT)
_LIGHTDASH_IMPORT_ERROR = None if _LIGHTDASH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Lightdash adapter"
)


_logger = logging.getLogger("oktimas.lightdash")


def is_lightdash_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIGHTDASH_AVAILABLE


def lightdash_memory_add(text: str, namespace: str = "lightdash") -> str:
    """Store a note in the OKTIMAS memory layer under the Lightdash namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lightdash_memory_search(query: str, namespace: str = "lightdash", k: int = 3) -> list:
    """Search OKTIMAS memory for Lightdash notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lightdash_get_info() -> dict:
    """Return Lightdash integration info for discovery/registry."""
    return {
        "name": "Lightdash",
        "repo": "https://github.com/lightdash/lightdash",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIGHTDASH_AVAILABLE,
        "load_error": _LIGHTDASH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lightdash_available",
            "lightdash_memory_add",
            "lightdash_memory_search",
        ],
    }


__all__ = [
    "is_lightdash_available",
    "lightdash_memory_add",
    "lightdash_memory_search",
    "lightdash_get_info",
]

if _LIGHTDASH_AVAILABLE:
    _logger.info("Lightdash adapter configured")
else:
    _logger.debug("Lightdash adapter not configured")
