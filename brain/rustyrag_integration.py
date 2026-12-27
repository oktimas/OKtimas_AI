"""RustyRAG integration for OKTIMAS.

RustyRAG (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rustyrag/rustyrag

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RUSTYRAG_URL',)
_RUSTYRAG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RUSTYRAG_ENDPOINT = _val
        break
_RUSTYRAG_AVAILABLE = bool(_RUSTYRAG_ENDPOINT)
_RUSTYRAG_IMPORT_ERROR = None if _RUSTYRAG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RustyRAG adapter"
)


_logger = logging.getLogger("oktimas.rustyrag")


def is_rustyrag_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RUSTYRAG_AVAILABLE


def rustyrag_memory_add(text: str, namespace: str = "rustyrag") -> str:
    """Store a note in the OKTIMAS memory layer under the RustyRAG namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rustyrag_memory_search(query: str, namespace: str = "rustyrag", k: int = 3) -> list:
    """Search OKTIMAS memory for RustyRAG notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rustyrag_get_info() -> dict:
    """Return RustyRAG integration info for discovery/registry."""
    return {
        "name": "RustyRAG",
        "repo": "https://github.com/rustyrag/rustyrag",
        "license": "unverified",
        "kind": "adapter",
        "available": _RUSTYRAG_AVAILABLE,
        "load_error": _RUSTYRAG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rustyrag_available",
            "rustyrag_memory_add",
            "rustyrag_memory_search",
        ],
    }


__all__ = [
    "is_rustyrag_available",
    "rustyrag_memory_add",
    "rustyrag_memory_search",
    "rustyrag_get_info",
]

if _RUSTYRAG_AVAILABLE:
    _logger.info("RustyRAG adapter configured")
else:
    _logger.debug("RustyRAG adapter not configured")
