"""Photon integration for OKTIMAS.

Photon (unverified) [779] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/komoot/photon

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_PHOTON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PHOTON_ENDPOINT = _val
        break
_PHOTON_AVAILABLE = bool(_PHOTON_ENDPOINT)
_PHOTON_IMPORT_ERROR = None if _PHOTON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Photon adapter"
)


_logger = logging.getLogger("oktimas.photon")


def is_photon_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PHOTON_AVAILABLE


def photon_memory_add(text: str, namespace: str = "photon") -> str:
    """Store a note in the OKTIMAS memory layer under the Photon namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def photon_memory_search(query: str, namespace: str = "photon", k: int = 3) -> list:
    """Search OKTIMAS memory for Photon notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def photon_get_info() -> dict:
    """Return Photon integration info for discovery/registry."""
    return {
        "name": "Photon",
        "repo": "https://github.com/komoot/photon",
        "license": "unverified",
        "kind": "adapter",
        "available": _PHOTON_AVAILABLE,
        "load_error": _PHOTON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_photon_available",
            "photon_memory_add",
            "photon_memory_search",
        ],
    }


__all__ = [
    "is_photon_available",
    "photon_memory_add",
    "photon_memory_search",
    "photon_get_info",
]

if _PHOTON_AVAILABLE:
    _logger.info("Photon adapter configured")
else:
    _logger.debug("Photon adapter not configured")
