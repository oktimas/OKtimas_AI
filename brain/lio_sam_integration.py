"""LIO-SAM integration for OKTIMAS.

LIO-SAM (unverified) [167] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TixiaoShan/LIO-SAM

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIO_SAM_URL',)
_LIO_SAM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIO_SAM_ENDPOINT = _val
        break
_LIO_SAM_AVAILABLE = bool(_LIO_SAM_ENDPOINT)
_LIO_SAM_IMPORT_ERROR = None if _LIO_SAM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LIO-SAM adapter"
)


_logger = logging.getLogger("oktimas.lio_sam")


def is_lio_sam_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIO_SAM_AVAILABLE


def lio_sam_memory_add(text: str, namespace: str = "lio_sam") -> str:
    """Store a note in the OKTIMAS memory layer under the LIO-SAM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lio_sam_memory_search(query: str, namespace: str = "lio_sam", k: int = 3) -> list:
    """Search OKTIMAS memory for LIO-SAM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lio_sam_get_info() -> dict:
    """Return LIO-SAM integration info for discovery/registry."""
    return {
        "name": "LIO-SAM",
        "repo": "https://github.com/TixiaoShan/LIO-SAM",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIO_SAM_AVAILABLE,
        "load_error": _LIO_SAM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lio_sam_available",
            "lio_sam_memory_add",
            "lio_sam_memory_search",
        ],
    }


__all__ = [
    "is_lio_sam_available",
    "lio_sam_memory_add",
    "lio_sam_memory_search",
    "lio_sam_get_info",
]

if _LIO_SAM_AVAILABLE:
    _logger.info("LIO-SAM adapter configured")
else:
    _logger.debug("LIO-SAM adapter not configured")
