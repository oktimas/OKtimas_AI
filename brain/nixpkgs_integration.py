"""Nixpkgs integration for OKTIMAS.

Nixpkgs (unverified) [381] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NixOS/nixpkgs

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NIXPKGS_URL',)
_NIXPKGS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NIXPKGS_ENDPOINT = _val
        break
_NIXPKGS_AVAILABLE = bool(_NIXPKGS_ENDPOINT)
_NIXPKGS_IMPORT_ERROR = None if _NIXPKGS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Nixpkgs adapter"
)


_logger = logging.getLogger("oktimas.nixpkgs")


def is_nixpkgs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NIXPKGS_AVAILABLE


def nixpkgs_memory_add(text: str, namespace: str = "nixpkgs") -> str:
    """Store a note in the OKTIMAS memory layer under the Nixpkgs namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nixpkgs_memory_search(query: str, namespace: str = "nixpkgs", k: int = 3) -> list:
    """Search OKTIMAS memory for Nixpkgs notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nixpkgs_get_info() -> dict:
    """Return Nixpkgs integration info for discovery/registry."""
    return {
        "name": "Nixpkgs",
        "repo": "https://github.com/NixOS/nixpkgs",
        "license": "unverified",
        "kind": "adapter",
        "available": _NIXPKGS_AVAILABLE,
        "load_error": _NIXPKGS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nixpkgs_available",
            "nixpkgs_memory_add",
            "nixpkgs_memory_search",
        ],
    }


__all__ = [
    "is_nixpkgs_available",
    "nixpkgs_memory_add",
    "nixpkgs_memory_search",
    "nixpkgs_get_info",
]

if _NIXPKGS_AVAILABLE:
    _logger.info("Nixpkgs adapter configured")
else:
    _logger.debug("Nixpkgs adapter not configured")
