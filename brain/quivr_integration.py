"""Quivr integration for OKTIMAS.

Quivr (Apache-2.0) [B260] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/QuivrHQ/quivr

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('QUIVR_URL',)
_QUIVR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _QUIVR_ENDPOINT = _val
        break
_QUIVR_AVAILABLE = bool(_QUIVR_ENDPOINT)
_QUIVR_IMPORT_ERROR = None if _QUIVR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Quivr adapter"
)


_logger = logging.getLogger("oktimas.quivr")


def is_quivr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _QUIVR_AVAILABLE


def quivr_memory_add(text: str, namespace: str = "quivr") -> str:
    """Store a note in the OKTIMAS memory layer under the Quivr namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def quivr_memory_search(query: str, namespace: str = "quivr", k: int = 3) -> list:
    """Search OKTIMAS memory for Quivr notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def quivr_get_info() -> dict:
    """Return Quivr integration info for discovery/registry."""
    return {
        "name": "Quivr",
        "repo": "https://github.com/QuivrHQ/quivr",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _QUIVR_AVAILABLE,
        "load_error": _QUIVR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_quivr_available",
            "quivr_memory_add",
            "quivr_memory_search",
        ],
    }


__all__ = [
    "is_quivr_available",
    "quivr_memory_add",
    "quivr_memory_search",
    "quivr_get_info",
]

if _QUIVR_AVAILABLE:
    _logger.info("Quivr adapter configured")
else:
    _logger.debug("Quivr adapter not configured")
