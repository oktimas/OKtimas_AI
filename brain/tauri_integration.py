"""Tauri integration for OKTIMAS.

Tauri (unverified) [521] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tauri-apps/tauri

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_TAURI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TAURI_ENDPOINT = _val
        break
_TAURI_AVAILABLE = bool(_TAURI_ENDPOINT)
_TAURI_IMPORT_ERROR = None if _TAURI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Tauri adapter"
)


_logger = logging.getLogger("oktimas.tauri")


def is_tauri_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TAURI_AVAILABLE


def tauri_memory_add(text: str, namespace: str = "tauri") -> str:
    """Store a note in the OKTIMAS memory layer under the Tauri namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tauri_memory_search(query: str, namespace: str = "tauri", k: int = 3) -> list:
    """Search OKTIMAS memory for Tauri notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tauri_get_info() -> dict:
    """Return Tauri integration info for discovery/registry."""
    return {
        "name": "Tauri",
        "repo": "https://github.com/tauri-apps/tauri",
        "license": "unverified",
        "kind": "adapter",
        "available": _TAURI_AVAILABLE,
        "load_error": _TAURI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tauri_available",
            "tauri_memory_add",
            "tauri_memory_search",
        ],
    }


__all__ = [
    "is_tauri_available",
    "tauri_memory_add",
    "tauri_memory_search",
    "tauri_get_info",
]

if _TAURI_AVAILABLE:
    _logger.info("Tauri adapter configured")
else:
    _logger.debug("Tauri adapter not configured")
