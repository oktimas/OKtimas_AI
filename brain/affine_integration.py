"""AFFiNE integration for OKTIMAS.

AFFiNE (unverified) [744] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/toeverything/AFFiNE

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_AFFINE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AFFINE_ENDPOINT = _val
        break
_AFFINE_AVAILABLE = bool(_AFFINE_ENDPOINT)
_AFFINE_IMPORT_ERROR = None if _AFFINE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AFFiNE adapter"
)


_logger = logging.getLogger("oktimas.affine")


def is_affine_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AFFINE_AVAILABLE


def affine_memory_add(text: str, namespace: str = "affine") -> str:
    """Store a note in the OKTIMAS memory layer under the AFFiNE namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def affine_memory_search(query: str, namespace: str = "affine", k: int = 3) -> list:
    """Search OKTIMAS memory for AFFiNE notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def affine_get_info() -> dict:
    """Return AFFiNE integration info for discovery/registry."""
    return {
        "name": "AFFiNE",
        "repo": "https://github.com/toeverything/AFFiNE",
        "license": "unverified",
        "kind": "adapter",
        "available": _AFFINE_AVAILABLE,
        "load_error": _AFFINE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_affine_available",
            "affine_memory_add",
            "affine_memory_search",
        ],
    }


__all__ = [
    "is_affine_available",
    "affine_memory_add",
    "affine_memory_search",
    "affine_get_info",
]

if _AFFINE_AVAILABLE:
    _logger.info("AFFiNE adapter configured")
else:
    _logger.debug("AFFiNE adapter not configured")
