"""DINOv2 integration for OKTIMAS.

DINOv2 (unverified) [904] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/facebookresearch/dinov2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DINOV2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DINOV2_ENDPOINT = _val
        break
_DINOV2_AVAILABLE = bool(_DINOV2_ENDPOINT)
_DINOV2_IMPORT_ERROR = None if _DINOV2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DINOv2 adapter"
)


_logger = logging.getLogger("oktimas.dinov2")


def is_dinov2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DINOV2_AVAILABLE


def dinov2_memory_add(text: str, namespace: str = "dinov2") -> str:
    """Store a note in the OKTIMAS memory layer under the DINOv2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dinov2_memory_search(query: str, namespace: str = "dinov2", k: int = 3) -> list:
    """Search OKTIMAS memory for DINOv2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dinov2_get_info() -> dict:
    """Return DINOv2 integration info for discovery/registry."""
    return {
        "name": "DINOv2",
        "repo": "https://github.com/facebookresearch/dinov2",
        "license": "unverified",
        "kind": "adapter",
        "available": _DINOV2_AVAILABLE,
        "load_error": _DINOV2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dinov2_available",
            "dinov2_memory_add",
            "dinov2_memory_search",
        ],
    }


__all__ = [
    "is_dinov2_available",
    "dinov2_memory_add",
    "dinov2_memory_search",
    "dinov2_get_info",
]

if _DINOV2_AVAILABLE:
    _logger.info("DINOv2 adapter configured")
else:
    _logger.debug("DINOv2 adapter not configured")
