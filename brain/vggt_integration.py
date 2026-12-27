"""VGGT integration for OKTIMAS.

VGGT (unverified) [151] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/facebookresearch/vggt

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VGGT_URL',)
_VGGT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VGGT_ENDPOINT = _val
        break
_VGGT_AVAILABLE = bool(_VGGT_ENDPOINT)
_VGGT_IMPORT_ERROR = None if _VGGT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the VGGT adapter"
)


_logger = logging.getLogger("oktimas.vggt")


def is_vggt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VGGT_AVAILABLE


def vggt_memory_add(text: str, namespace: str = "vggt") -> str:
    """Store a note in the OKTIMAS memory layer under the VGGT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vggt_memory_search(query: str, namespace: str = "vggt", k: int = 3) -> list:
    """Search OKTIMAS memory for VGGT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vggt_get_info() -> dict:
    """Return VGGT integration info for discovery/registry."""
    return {
        "name": "VGGT",
        "repo": "https://github.com/facebookresearch/vggt",
        "license": "unverified",
        "kind": "adapter",
        "available": _VGGT_AVAILABLE,
        "load_error": _VGGT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vggt_available",
            "vggt_memory_add",
            "vggt_memory_search",
        ],
    }


__all__ = [
    "is_vggt_available",
    "vggt_memory_add",
    "vggt_memory_search",
    "vggt_get_info",
]

if _VGGT_AVAILABLE:
    _logger.info("VGGT adapter configured")
else:
    _logger.debug("VGGT adapter not configured")
