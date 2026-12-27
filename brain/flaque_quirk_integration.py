"""Flaque/quirk integration for OKTIMAS.

Flaque/quirk (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Flaque/quirk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FLAQUE_QUIRK_URL',)
_FLAQUE_QUIRK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FLAQUE_QUIRK_ENDPOINT = _val
        break
_FLAQUE_QUIRK_AVAILABLE = bool(_FLAQUE_QUIRK_ENDPOINT)
_FLAQUE_QUIRK_IMPORT_ERROR = None if _FLAQUE_QUIRK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Flaque/quirk adapter"
)


_logger = logging.getLogger("oktimas.flaque_quirk")


def is_flaque_quirk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FLAQUE_QUIRK_AVAILABLE


def flaque_quirk_memory_add(text: str, namespace: str = "flaque_quirk") -> str:
    """Store a note in the OKTIMAS memory layer under the Flaque/quirk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def flaque_quirk_memory_search(query: str, namespace: str = "flaque_quirk", k: int = 3) -> list:
    """Search OKTIMAS memory for Flaque/quirk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def flaque_quirk_get_info() -> dict:
    """Return Flaque/quirk integration info for discovery/registry."""
    return {
        "name": "Flaque/quirk",
        "repo": "https://github.com/Flaque/quirk",
        "license": "unverified",
        "kind": "adapter",
        "available": _FLAQUE_QUIRK_AVAILABLE,
        "load_error": _FLAQUE_QUIRK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_flaque_quirk_available",
            "flaque_quirk_memory_add",
            "flaque_quirk_memory_search",
        ],
    }


__all__ = [
    "is_flaque_quirk_available",
    "flaque_quirk_memory_add",
    "flaque_quirk_memory_search",
    "flaque_quirk_get_info",
]

if _FLAQUE_QUIRK_AVAILABLE:
    _logger.info("Flaque/quirk adapter configured")
else:
    _logger.debug("Flaque/quirk adapter not configured")
