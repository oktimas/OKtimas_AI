"""Vaultwarden integration for OKTIMAS.

Vaultwarden (unverified) [421] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dani-garcia/vaultwarden

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_VAULTWARDEN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VAULTWARDEN_ENDPOINT = _val
        break
_VAULTWARDEN_AVAILABLE = bool(_VAULTWARDEN_ENDPOINT)
_VAULTWARDEN_IMPORT_ERROR = None if _VAULTWARDEN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Vaultwarden adapter"
)


_logger = logging.getLogger("oktimas.vaultwarden")


def is_vaultwarden_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VAULTWARDEN_AVAILABLE


def vaultwarden_memory_add(text: str, namespace: str = "vaultwarden") -> str:
    """Store a note in the OKTIMAS memory layer under the Vaultwarden namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vaultwarden_memory_search(query: str, namespace: str = "vaultwarden", k: int = 3) -> list:
    """Search OKTIMAS memory for Vaultwarden notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vaultwarden_get_info() -> dict:
    """Return Vaultwarden integration info for discovery/registry."""
    return {
        "name": "Vaultwarden",
        "repo": "https://github.com/dani-garcia/vaultwarden",
        "license": "unverified",
        "kind": "adapter",
        "available": _VAULTWARDEN_AVAILABLE,
        "load_error": _VAULTWARDEN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vaultwarden_available",
            "vaultwarden_memory_add",
            "vaultwarden_memory_search",
        ],
    }


__all__ = [
    "is_vaultwarden_available",
    "vaultwarden_memory_add",
    "vaultwarden_memory_search",
    "vaultwarden_get_info",
]

if _VAULTWARDEN_AVAILABLE:
    _logger.info("Vaultwarden adapter configured")
else:
    _logger.debug("Vaultwarden adapter not configured")
