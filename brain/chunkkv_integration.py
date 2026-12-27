"""ChunkKV integration for OKTIMAS.

ChunkKV (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sarvanithin/chunkkv

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHUNKKV_URL',)
_CHUNKKV_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHUNKKV_ENDPOINT = _val
        break
_CHUNKKV_AVAILABLE = bool(_CHUNKKV_ENDPOINT)
_CHUNKKV_IMPORT_ERROR = None if _CHUNKKV_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ChunkKV adapter"
)


_logger = logging.getLogger("oktimas.chunkkv")


def is_chunkkv_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHUNKKV_AVAILABLE


def chunkkv_memory_add(text: str, namespace: str = "chunkkv") -> str:
    """Store a note in the OKTIMAS memory layer under the ChunkKV namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chunkkv_memory_search(query: str, namespace: str = "chunkkv", k: int = 3) -> list:
    """Search OKTIMAS memory for ChunkKV notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chunkkv_get_info() -> dict:
    """Return ChunkKV integration info for discovery/registry."""
    return {
        "name": "ChunkKV",
        "repo": "https://github.com/sarvanithin/chunkkv",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHUNKKV_AVAILABLE,
        "load_error": _CHUNKKV_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chunkkv_available",
            "chunkkv_memory_add",
            "chunkkv_memory_search",
        ],
    }


__all__ = [
    "is_chunkkv_available",
    "chunkkv_memory_add",
    "chunkkv_memory_search",
    "chunkkv_get_info",
]

if _CHUNKKV_AVAILABLE:
    _logger.info("ChunkKV adapter configured")
else:
    _logger.debug("ChunkKV adapter not configured")
