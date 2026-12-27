"""Godot integration for OKTIMAS.

Godot (unverified) [872] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/godotengine/godot

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_GODOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GODOT_ENDPOINT = _val
        break
_GODOT_AVAILABLE = bool(_GODOT_ENDPOINT)
_GODOT_IMPORT_ERROR = None if _GODOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Godot adapter"
)


_logger = logging.getLogger("oktimas.godot")


def is_godot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GODOT_AVAILABLE


def godot_memory_add(text: str, namespace: str = "godot") -> str:
    """Store a note in the OKTIMAS memory layer under the Godot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def godot_memory_search(query: str, namespace: str = "godot", k: int = 3) -> list:
    """Search OKTIMAS memory for Godot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def godot_get_info() -> dict:
    """Return Godot integration info for discovery/registry."""
    return {
        "name": "Godot",
        "repo": "https://github.com/godotengine/godot",
        "license": "unverified",
        "kind": "adapter",
        "available": _GODOT_AVAILABLE,
        "load_error": _GODOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_godot_available",
            "godot_memory_add",
            "godot_memory_search",
        ],
    }


__all__ = [
    "is_godot_available",
    "godot_memory_add",
    "godot_memory_search",
    "godot_get_info",
]

if _GODOT_AVAILABLE:
    _logger.info("Godot adapter configured")
else:
    _logger.debug("Godot adapter not configured")
