"""UltraRAG integration for OKTIMAS.

UltraRAG (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenBMB/UltraRAG

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ULTRARAG_URL',)
_ULTRARAG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ULTRARAG_ENDPOINT = _val
        break
_ULTRARAG_AVAILABLE = bool(_ULTRARAG_ENDPOINT)
_ULTRARAG_IMPORT_ERROR = None if _ULTRARAG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the UltraRAG adapter"
)


_logger = logging.getLogger("oktimas.ultrarag")


def is_ultrarag_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ULTRARAG_AVAILABLE


def ultrarag_memory_add(text: str, namespace: str = "ultrarag") -> str:
    """Store a note in the OKTIMAS memory layer under the UltraRAG namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ultrarag_memory_search(query: str, namespace: str = "ultrarag", k: int = 3) -> list:
    """Search OKTIMAS memory for UltraRAG notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ultrarag_get_info() -> dict:
    """Return UltraRAG integration info for discovery/registry."""
    return {
        "name": "UltraRAG",
        "repo": "https://github.com/OpenBMB/UltraRAG",
        "license": "unverified",
        "kind": "adapter",
        "available": _ULTRARAG_AVAILABLE,
        "load_error": _ULTRARAG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ultrarag_available",
            "ultrarag_memory_add",
            "ultrarag_memory_search",
        ],
    }


__all__ = [
    "is_ultrarag_available",
    "ultrarag_memory_add",
    "ultrarag_memory_search",
    "ultrarag_get_info",
]

if _ULTRARAG_AVAILABLE:
    _logger.info("UltraRAG adapter configured")
else:
    _logger.debug("UltraRAG adapter not configured")
