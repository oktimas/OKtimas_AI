"""Pix2Struct integration for OKTIMAS.

Pix2Struct (unverified) [40] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/google-research/pix2struct

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PIX2STRUCT_URL',)
_PIX2STRUCT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PIX2STRUCT_ENDPOINT = _val
        break
_PIX2STRUCT_AVAILABLE = bool(_PIX2STRUCT_ENDPOINT)
_PIX2STRUCT_IMPORT_ERROR = None if _PIX2STRUCT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Pix2Struct adapter"
)


_logger = logging.getLogger("oktimas.pix2struct")


def is_pix2struct_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PIX2STRUCT_AVAILABLE


def pix2struct_memory_add(text: str, namespace: str = "pix2struct") -> str:
    """Store a note in the OKTIMAS memory layer under the Pix2Struct namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pix2struct_memory_search(query: str, namespace: str = "pix2struct", k: int = 3) -> list:
    """Search OKTIMAS memory for Pix2Struct notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pix2struct_get_info() -> dict:
    """Return Pix2Struct integration info for discovery/registry."""
    return {
        "name": "Pix2Struct",
        "repo": "https://github.com/google-research/pix2struct",
        "license": "unverified",
        "kind": "adapter",
        "available": _PIX2STRUCT_AVAILABLE,
        "load_error": _PIX2STRUCT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pix2struct_available",
            "pix2struct_memory_add",
            "pix2struct_memory_search",
        ],
    }


__all__ = [
    "is_pix2struct_available",
    "pix2struct_memory_add",
    "pix2struct_memory_search",
    "pix2struct_get_info",
]

if _PIX2STRUCT_AVAILABLE:
    _logger.info("Pix2Struct adapter configured")
else:
    _logger.debug("Pix2Struct adapter not configured")
