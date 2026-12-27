"""Detectron2 integration for OKTIMAS.

Detectron2 (unverified) [898] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/facebookresearch/detectron2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DETECTRON2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DETECTRON2_ENDPOINT = _val
        break
_DETECTRON2_AVAILABLE = bool(_DETECTRON2_ENDPOINT)
_DETECTRON2_IMPORT_ERROR = None if _DETECTRON2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Detectron2 adapter"
)


_logger = logging.getLogger("oktimas.detectron2")


def is_detectron2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DETECTRON2_AVAILABLE


def detectron2_memory_add(text: str, namespace: str = "detectron2") -> str:
    """Store a note in the OKTIMAS memory layer under the Detectron2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def detectron2_memory_search(query: str, namespace: str = "detectron2", k: int = 3) -> list:
    """Search OKTIMAS memory for Detectron2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def detectron2_get_info() -> dict:
    """Return Detectron2 integration info for discovery/registry."""
    return {
        "name": "Detectron2",
        "repo": "https://github.com/facebookresearch/detectron2",
        "license": "unverified",
        "kind": "adapter",
        "available": _DETECTRON2_AVAILABLE,
        "load_error": _DETECTRON2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_detectron2_available",
            "detectron2_memory_add",
            "detectron2_memory_search",
        ],
    }


__all__ = [
    "is_detectron2_available",
    "detectron2_memory_add",
    "detectron2_memory_search",
    "detectron2_get_info",
]

if _DETECTRON2_AVAILABLE:
    _logger.info("Detectron2 adapter configured")
else:
    _logger.debug("Detectron2 adapter not configured")
