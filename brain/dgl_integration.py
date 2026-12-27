"""dgl integration for OKTIMAS.

dgl (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dmlc/dgl

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DGL_URL',)
_DGL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DGL_ENDPOINT = _val
        break
_DGL_AVAILABLE = bool(_DGL_ENDPOINT)
_DGL_IMPORT_ERROR = None if _DGL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dgl adapter"
)


_logger = logging.getLogger("oktimas.dgl")


def is_dgl_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DGL_AVAILABLE


def dgl_memory_add(text: str, namespace: str = "dgl") -> str:
    """Store a note in the OKTIMAS memory layer under the dgl namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dgl_memory_search(query: str, namespace: str = "dgl", k: int = 3) -> list:
    """Search OKTIMAS memory for dgl notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dgl_get_info() -> dict:
    """Return dgl integration info for discovery/registry."""
    return {
        "name": "dgl",
        "repo": "https://github.com/dmlc/dgl",
        "license": "unverified",
        "kind": "adapter",
        "available": _DGL_AVAILABLE,
        "load_error": _DGL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dgl_available",
            "dgl_memory_add",
            "dgl_memory_search",
        ],
    }


__all__ = [
    "is_dgl_available",
    "dgl_memory_add",
    "dgl_memory_search",
    "dgl_get_info",
]

if _DGL_AVAILABLE:
    _logger.info("dgl adapter configured")
else:
    _logger.debug("dgl adapter not configured")
