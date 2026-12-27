"""AutodeskAILab/BRepNet integration for OKTIMAS.

AutodeskAILab/BRepNet (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/AutodeskAILab/BRepNet

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUTODESKAILAB_BREPNET_URL',)
_AUTODESKAILAB_BREPNET_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTODESKAILAB_BREPNET_ENDPOINT = _val
        break
_AUTODESKAILAB_BREPNET_AVAILABLE = bool(_AUTODESKAILAB_BREPNET_ENDPOINT)
_AUTODESKAILAB_BREPNET_IMPORT_ERROR = None if _AUTODESKAILAB_BREPNET_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AutodeskAILab/BRepNet adapter"
)


_logger = logging.getLogger("oktimas.autodeskailab_brepnet")


def is_autodeskailab_brepnet_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTODESKAILAB_BREPNET_AVAILABLE


def autodeskailab_brepnet_memory_add(text: str, namespace: str = "autodeskailab_brepnet") -> str:
    """Store a note in the OKTIMAS memory layer under the AutodeskAILab/BRepNet namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def autodeskailab_brepnet_memory_search(query: str, namespace: str = "autodeskailab_brepnet", k: int = 3) -> list:
    """Search OKTIMAS memory for AutodeskAILab/BRepNet notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def autodeskailab_brepnet_get_info() -> dict:
    """Return AutodeskAILab/BRepNet integration info for discovery/registry."""
    return {
        "name": "AutodeskAILab/BRepNet",
        "repo": "https://github.com/AutodeskAILab/BRepNet",
        "license": "unverified",
        "kind": "adapter",
        "available": _AUTODESKAILAB_BREPNET_AVAILABLE,
        "load_error": _AUTODESKAILAB_BREPNET_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_autodeskailab_brepnet_available",
            "autodeskailab_brepnet_memory_add",
            "autodeskailab_brepnet_memory_search",
        ],
    }


__all__ = [
    "is_autodeskailab_brepnet_available",
    "autodeskailab_brepnet_memory_add",
    "autodeskailab_brepnet_memory_search",
    "autodeskailab_brepnet_get_info",
]

if _AUTODESKAILAB_BREPNET_AVAILABLE:
    _logger.info("AutodeskAILab/BRepNet adapter configured")
else:
    _logger.debug("AutodeskAILab/BRepNet adapter not configured")
