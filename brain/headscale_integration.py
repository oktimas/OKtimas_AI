"""Headscale integration for OKTIMAS.

Headscale (unverified) [267] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/juanfont/headscale

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HEADSCALE_URL',)
_HEADSCALE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HEADSCALE_ENDPOINT = _val
        break
_HEADSCALE_AVAILABLE = bool(_HEADSCALE_ENDPOINT)
_HEADSCALE_IMPORT_ERROR = None if _HEADSCALE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Headscale adapter"
)


_logger = logging.getLogger("oktimas.headscale")


def is_headscale_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HEADSCALE_AVAILABLE


def headscale_memory_add(text: str, namespace: str = "headscale") -> str:
    """Store a note in the OKTIMAS memory layer under the Headscale namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def headscale_memory_search(query: str, namespace: str = "headscale", k: int = 3) -> list:
    """Search OKTIMAS memory for Headscale notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def headscale_get_info() -> dict:
    """Return Headscale integration info for discovery/registry."""
    return {
        "name": "Headscale",
        "repo": "https://github.com/juanfont/headscale",
        "license": "unverified",
        "kind": "adapter",
        "available": _HEADSCALE_AVAILABLE,
        "load_error": _HEADSCALE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_headscale_available",
            "headscale_memory_add",
            "headscale_memory_search",
        ],
    }


__all__ = [
    "is_headscale_available",
    "headscale_memory_add",
    "headscale_memory_search",
    "headscale_get_info",
]

if _HEADSCALE_AVAILABLE:
    _logger.info("Headscale adapter configured")
else:
    _logger.debug("Headscale adapter not configured")
