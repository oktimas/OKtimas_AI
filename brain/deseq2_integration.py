"""DESeq2 integration for OKTIMAS.

DESeq2 (unverified) [1016] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/thelovelab/DESeq2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DESEQ2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DESEQ2_ENDPOINT = _val
        break
_DESEQ2_AVAILABLE = bool(_DESEQ2_ENDPOINT)
_DESEQ2_IMPORT_ERROR = None if _DESEQ2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DESeq2 adapter"
)


_logger = logging.getLogger("oktimas.deseq2")


def is_deseq2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DESEQ2_AVAILABLE


def deseq2_memory_add(text: str, namespace: str = "deseq2") -> str:
    """Store a note in the OKTIMAS memory layer under the DESeq2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deseq2_memory_search(query: str, namespace: str = "deseq2", k: int = 3) -> list:
    """Search OKTIMAS memory for DESeq2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deseq2_get_info() -> dict:
    """Return DESeq2 integration info for discovery/registry."""
    return {
        "name": "DESeq2",
        "repo": "https://github.com/thelovelab/DESeq2",
        "license": "unverified",
        "kind": "adapter",
        "available": _DESEQ2_AVAILABLE,
        "load_error": _DESEQ2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deseq2_available",
            "deseq2_memory_add",
            "deseq2_memory_search",
        ],
    }


__all__ = [
    "is_deseq2_available",
    "deseq2_memory_add",
    "deseq2_memory_search",
    "deseq2_get_info",
]

if _DESEQ2_AVAILABLE:
    _logger.info("DESeq2 adapter configured")
else:
    _logger.debug("DESeq2 adapter not configured")
