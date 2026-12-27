"""VectorChord integration for OKTIMAS.

VectorChord (unverified) [462] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/supervc-stack/VectorChord

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VECTORCHORD_URL',)
_VECTORCHORD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VECTORCHORD_ENDPOINT = _val
        break
_VECTORCHORD_AVAILABLE = bool(_VECTORCHORD_ENDPOINT)
_VECTORCHORD_IMPORT_ERROR = None if _VECTORCHORD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the VectorChord adapter"
)


_logger = logging.getLogger("oktimas.vectorchord")


def is_vectorchord_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VECTORCHORD_AVAILABLE


def vectorchord_memory_add(text: str, namespace: str = "vectorchord") -> str:
    """Store a note in the OKTIMAS memory layer under the VectorChord namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vectorchord_memory_search(query: str, namespace: str = "vectorchord", k: int = 3) -> list:
    """Search OKTIMAS memory for VectorChord notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vectorchord_get_info() -> dict:
    """Return VectorChord integration info for discovery/registry."""
    return {
        "name": "VectorChord",
        "repo": "https://github.com/supervc-stack/VectorChord",
        "license": "unverified",
        "kind": "adapter",
        "available": _VECTORCHORD_AVAILABLE,
        "load_error": _VECTORCHORD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vectorchord_available",
            "vectorchord_memory_add",
            "vectorchord_memory_search",
        ],
    }


__all__ = [
    "is_vectorchord_available",
    "vectorchord_memory_add",
    "vectorchord_memory_search",
    "vectorchord_get_info",
]

if _VECTORCHORD_AVAILABLE:
    _logger.info("VectorChord adapter configured")
else:
    _logger.debug("VectorChord adapter not configured")
