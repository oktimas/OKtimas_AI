"""Tasmota integration for OKTIMAS.

Tasmota (unverified) [801] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/arendst/Tasmota

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_TASMOTA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TASMOTA_ENDPOINT = _val
        break
_TASMOTA_AVAILABLE = bool(_TASMOTA_ENDPOINT)
_TASMOTA_IMPORT_ERROR = None if _TASMOTA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Tasmota adapter"
)


_logger = logging.getLogger("oktimas.tasmota")


def is_tasmota_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TASMOTA_AVAILABLE


def tasmota_memory_add(text: str, namespace: str = "tasmota") -> str:
    """Store a note in the OKTIMAS memory layer under the Tasmota namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tasmota_memory_search(query: str, namespace: str = "tasmota", k: int = 3) -> list:
    """Search OKTIMAS memory for Tasmota notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tasmota_get_info() -> dict:
    """Return Tasmota integration info for discovery/registry."""
    return {
        "name": "Tasmota",
        "repo": "https://github.com/arendst/Tasmota",
        "license": "unverified",
        "kind": "adapter",
        "available": _TASMOTA_AVAILABLE,
        "load_error": _TASMOTA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tasmota_available",
            "tasmota_memory_add",
            "tasmota_memory_search",
        ],
    }


__all__ = [
    "is_tasmota_available",
    "tasmota_memory_add",
    "tasmota_memory_search",
    "tasmota_get_info",
]

if _TASMOTA_AVAILABLE:
    _logger.info("Tasmota adapter configured")
else:
    _logger.debug("Tasmota adapter not configured")
