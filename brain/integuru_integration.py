"""Integuru integration for OKTIMAS.

Integuru (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/integuru-ai/integuru

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('INTEGURU_URL',)
_INTEGURU_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INTEGURU_ENDPOINT = _val
        break
_INTEGURU_AVAILABLE = bool(_INTEGURU_ENDPOINT)
_INTEGURU_IMPORT_ERROR = None if _INTEGURU_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Integuru adapter"
)


_logger = logging.getLogger("oktimas.integuru")


def is_integuru_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INTEGURU_AVAILABLE


def integuru_memory_add(text: str, namespace: str = "integuru") -> str:
    """Store a note in the OKTIMAS memory layer under the Integuru namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def integuru_memory_search(query: str, namespace: str = "integuru", k: int = 3) -> list:
    """Search OKTIMAS memory for Integuru notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def integuru_get_info() -> dict:
    """Return Integuru integration info for discovery/registry."""
    return {
        "name": "Integuru",
        "repo": "https://github.com/integuru-ai/integuru",
        "license": "unverified",
        "kind": "adapter",
        "available": _INTEGURU_AVAILABLE,
        "load_error": _INTEGURU_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_integuru_available",
            "integuru_memory_add",
            "integuru_memory_search",
        ],
    }


__all__ = [
    "is_integuru_available",
    "integuru_memory_add",
    "integuru_memory_search",
    "integuru_get_info",
]

if _INTEGURU_AVAILABLE:
    _logger.info("Integuru adapter configured")
else:
    _logger.debug("Integuru adapter not configured")
