"""Decepticon integration for OKTIMAS.

Decepticon (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bittersecurity/decepticon

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DECEPTICON_URL',)
_DECEPTICON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DECEPTICON_ENDPOINT = _val
        break
_DECEPTICON_AVAILABLE = bool(_DECEPTICON_ENDPOINT)
_DECEPTICON_IMPORT_ERROR = None if _DECEPTICON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Decepticon adapter"
)


_logger = logging.getLogger("oktimas.decepticon")


def is_decepticon_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DECEPTICON_AVAILABLE


def decepticon_memory_add(text: str, namespace: str = "decepticon") -> str:
    """Store a note in the OKTIMAS memory layer under the Decepticon namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def decepticon_memory_search(query: str, namespace: str = "decepticon", k: int = 3) -> list:
    """Search OKTIMAS memory for Decepticon notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def decepticon_get_info() -> dict:
    """Return Decepticon integration info for discovery/registry."""
    return {
        "name": "Decepticon",
        "repo": "https://github.com/bittersecurity/decepticon",
        "license": "unverified",
        "kind": "adapter",
        "available": _DECEPTICON_AVAILABLE,
        "load_error": _DECEPTICON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_decepticon_available",
            "decepticon_memory_add",
            "decepticon_memory_search",
        ],
    }


__all__ = [
    "is_decepticon_available",
    "decepticon_memory_add",
    "decepticon_memory_search",
    "decepticon_get_info",
]

if _DECEPTICON_AVAILABLE:
    _logger.info("Decepticon adapter configured")
else:
    _logger.debug("Decepticon adapter not configured")
