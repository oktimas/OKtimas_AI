"""Seurat integration for OKTIMAS.

Seurat (unverified) [1005] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/satijalab/seurat

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SEURAT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SEURAT_ENDPOINT = _val
        break
_SEURAT_AVAILABLE = bool(_SEURAT_ENDPOINT)
_SEURAT_IMPORT_ERROR = None if _SEURAT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Seurat adapter"
)


_logger = logging.getLogger("oktimas.seurat")


def is_seurat_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SEURAT_AVAILABLE


def seurat_memory_add(text: str, namespace: str = "seurat") -> str:
    """Store a note in the OKTIMAS memory layer under the Seurat namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def seurat_memory_search(query: str, namespace: str = "seurat", k: int = 3) -> list:
    """Search OKTIMAS memory for Seurat notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def seurat_get_info() -> dict:
    """Return Seurat integration info for discovery/registry."""
    return {
        "name": "Seurat",
        "repo": "https://github.com/satijalab/seurat",
        "license": "unverified",
        "kind": "adapter",
        "available": _SEURAT_AVAILABLE,
        "load_error": _SEURAT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_seurat_available",
            "seurat_memory_add",
            "seurat_memory_search",
        ],
    }


__all__ = [
    "is_seurat_available",
    "seurat_memory_add",
    "seurat_memory_search",
    "seurat_get_info",
]

if _SEURAT_AVAILABLE:
    _logger.info("Seurat adapter configured")
else:
    _logger.debug("Seurat adapter not configured")
