"""Nmap integration for OKTIMAS.

Nmap (unverified) [449] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nmap/nmap

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_NMAP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NMAP_ENDPOINT = _val
        break
_NMAP_AVAILABLE = bool(_NMAP_ENDPOINT)
_NMAP_IMPORT_ERROR = None if _NMAP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Nmap adapter"
)


_logger = logging.getLogger("oktimas.nmap")


def is_nmap_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NMAP_AVAILABLE


def nmap_memory_add(text: str, namespace: str = "nmap") -> str:
    """Store a note in the OKTIMAS memory layer under the Nmap namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nmap_memory_search(query: str, namespace: str = "nmap", k: int = 3) -> list:
    """Search OKTIMAS memory for Nmap notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nmap_get_info() -> dict:
    """Return Nmap integration info for discovery/registry."""
    return {
        "name": "Nmap",
        "repo": "https://github.com/nmap/nmap",
        "license": "unverified",
        "kind": "adapter",
        "available": _NMAP_AVAILABLE,
        "load_error": _NMAP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nmap_available",
            "nmap_memory_add",
            "nmap_memory_search",
        ],
    }


__all__ = [
    "is_nmap_available",
    "nmap_memory_add",
    "nmap_memory_search",
    "nmap_get_info",
]

if _NMAP_AVAILABLE:
    _logger.info("Nmap adapter configured")
else:
    _logger.debug("Nmap adapter not configured")
