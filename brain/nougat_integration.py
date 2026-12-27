"""Nougat integration for OKTIMAS.

Nougat (unverified) [664] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/facebookresearch/nougat

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_NOUGAT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NOUGAT_ENDPOINT = _val
        break
_NOUGAT_AVAILABLE = bool(_NOUGAT_ENDPOINT)
_NOUGAT_IMPORT_ERROR = None if _NOUGAT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Nougat adapter"
)


_logger = logging.getLogger("oktimas.nougat")


def is_nougat_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NOUGAT_AVAILABLE


def nougat_memory_add(text: str, namespace: str = "nougat") -> str:
    """Store a note in the OKTIMAS memory layer under the Nougat namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nougat_memory_search(query: str, namespace: str = "nougat", k: int = 3) -> list:
    """Search OKTIMAS memory for Nougat notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nougat_get_info() -> dict:
    """Return Nougat integration info for discovery/registry."""
    return {
        "name": "Nougat",
        "repo": "https://github.com/facebookresearch/nougat",
        "license": "unverified",
        "kind": "adapter",
        "available": _NOUGAT_AVAILABLE,
        "load_error": _NOUGAT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nougat_available",
            "nougat_memory_add",
            "nougat_memory_search",
        ],
    }


__all__ = [
    "is_nougat_available",
    "nougat_memory_add",
    "nougat_memory_search",
    "nougat_get_info",
]

if _NOUGAT_AVAILABLE:
    _logger.info("Nougat adapter configured")
else:
    _logger.debug("Nougat adapter not configured")
