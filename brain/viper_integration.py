"""Viper integration for OKTIMAS.

Viper (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/funnywolf/viper

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VIPER_URL',)
_VIPER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VIPER_ENDPOINT = _val
        break
_VIPER_AVAILABLE = bool(_VIPER_ENDPOINT)
_VIPER_IMPORT_ERROR = None if _VIPER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Viper adapter"
)


_logger = logging.getLogger("oktimas.viper")


def is_viper_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VIPER_AVAILABLE


def viper_memory_add(text: str, namespace: str = "viper") -> str:
    """Store a note in the OKTIMAS memory layer under the Viper namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def viper_memory_search(query: str, namespace: str = "viper", k: int = 3) -> list:
    """Search OKTIMAS memory for Viper notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def viper_get_info() -> dict:
    """Return Viper integration info for discovery/registry."""
    return {
        "name": "Viper",
        "repo": "https://github.com/funnywolf/viper",
        "license": "unverified",
        "kind": "adapter",
        "available": _VIPER_AVAILABLE,
        "load_error": _VIPER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_viper_available",
            "viper_memory_add",
            "viper_memory_search",
        ],
    }


__all__ = [
    "is_viper_available",
    "viper_memory_add",
    "viper_memory_search",
    "viper_get_info",
]

if _VIPER_AVAILABLE:
    _logger.info("Viper adapter configured")
else:
    _logger.debug("Viper adapter not configured")
