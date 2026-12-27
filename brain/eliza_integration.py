"""Eliza integration for OKTIMAS.

Eliza (MIT) [B13] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/elizaOS/eliza

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ELIZA_DIR',)
_ELIZA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ELIZA_ENDPOINT = _val
        break
_ELIZA_AVAILABLE = bool(_ELIZA_ENDPOINT)
_ELIZA_IMPORT_ERROR = None if _ELIZA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Eliza adapter"
)


_logger = logging.getLogger("oktimas.eliza")


def is_eliza_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ELIZA_AVAILABLE


def eliza_memory_add(text: str, namespace: str = "eliza") -> str:
    """Store a note in the OKTIMAS memory layer under the Eliza namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def eliza_memory_search(query: str, namespace: str = "eliza", k: int = 3) -> list:
    """Search OKTIMAS memory for Eliza notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def eliza_get_info() -> dict:
    """Return Eliza integration info for discovery/registry."""
    return {
        "name": "Eliza",
        "repo": "https://github.com/elizaOS/eliza",
        "license": "MIT",
        "kind": "adapter",
        "available": _ELIZA_AVAILABLE,
        "load_error": _ELIZA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_eliza_available",
            "eliza_memory_add",
            "eliza_memory_search",
        ],
    }


__all__ = [
    "is_eliza_available",
    "eliza_memory_add",
    "eliza_memory_search",
    "eliza_get_info",
]

if _ELIZA_AVAILABLE:
    _logger.info("Eliza adapter configured")
else:
    _logger.debug("Eliza adapter not configured")
