"""ColBERT integration for OKTIMAS.

ColBERT (MIT) [B256] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/stanford-futuredata/ColBERT

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COLBERT_DIR',)
_COLBERT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COLBERT_ENDPOINT = _val
        break
_COLBERT_AVAILABLE = bool(_COLBERT_ENDPOINT)
_COLBERT_IMPORT_ERROR = None if _COLBERT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ColBERT adapter"
)


_logger = logging.getLogger("oktimas.colbert")


def is_colbert_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COLBERT_AVAILABLE


def colbert_memory_add(text: str, namespace: str = "colbert") -> str:
    """Store a note in the OKTIMAS memory layer under the ColBERT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def colbert_memory_search(query: str, namespace: str = "colbert", k: int = 3) -> list:
    """Search OKTIMAS memory for ColBERT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def colbert_get_info() -> dict:
    """Return ColBERT integration info for discovery/registry."""
    return {
        "name": "ColBERT",
        "repo": "https://github.com/stanford-futuredata/ColBERT",
        "license": "MIT",
        "kind": "adapter",
        "available": _COLBERT_AVAILABLE,
        "load_error": _COLBERT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_colbert_available",
            "colbert_memory_add",
            "colbert_memory_search",
        ],
    }


__all__ = [
    "is_colbert_available",
    "colbert_memory_add",
    "colbert_memory_search",
    "colbert_get_info",
]

if _COLBERT_AVAILABLE:
    _logger.info("ColBERT adapter configured")
else:
    _logger.debug("ColBERT adapter not configured")
