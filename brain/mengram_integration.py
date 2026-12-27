"""Mengram integration for OKTIMAS.

Mengram (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alibaizhanov/mengram

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MENGRAM_URL',)
_MENGRAM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MENGRAM_ENDPOINT = _val
        break
_MENGRAM_AVAILABLE = bool(_MENGRAM_ENDPOINT)
_MENGRAM_IMPORT_ERROR = None if _MENGRAM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Mengram adapter"
)


_logger = logging.getLogger("oktimas.mengram")


def is_mengram_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MENGRAM_AVAILABLE


def mengram_memory_add(text: str, namespace: str = "mengram") -> str:
    """Store a note in the OKTIMAS memory layer under the Mengram namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mengram_memory_search(query: str, namespace: str = "mengram", k: int = 3) -> list:
    """Search OKTIMAS memory for Mengram notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mengram_get_info() -> dict:
    """Return Mengram integration info for discovery/registry."""
    return {
        "name": "Mengram",
        "repo": "https://github.com/alibaizhanov/mengram",
        "license": "unverified",
        "kind": "adapter",
        "available": _MENGRAM_AVAILABLE,
        "load_error": _MENGRAM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mengram_available",
            "mengram_memory_add",
            "mengram_memory_search",
        ],
    }


__all__ = [
    "is_mengram_available",
    "mengram_memory_add",
    "mengram_memory_search",
    "mengram_get_info",
]

if _MENGRAM_AVAILABLE:
    _logger.info("Mengram adapter configured")
else:
    _logger.debug("Mengram adapter not configured")
