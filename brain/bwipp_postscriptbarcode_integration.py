"""bwipp/postscriptbarcode integration for OKTIMAS.

bwipp/postscriptbarcode (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bwipp/postscriptbarcode

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BWIPP_POSTSCRIPTBARCODE_URL',)
_BWIPP_POSTSCRIPTBARCODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BWIPP_POSTSCRIPTBARCODE_ENDPOINT = _val
        break
_BWIPP_POSTSCRIPTBARCODE_AVAILABLE = bool(_BWIPP_POSTSCRIPTBARCODE_ENDPOINT)
_BWIPP_POSTSCRIPTBARCODE_IMPORT_ERROR = None if _BWIPP_POSTSCRIPTBARCODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bwipp/postscriptbarcode adapter"
)


_logger = logging.getLogger("oktimas.bwipp_postscriptbarcode")


def is_bwipp_postscriptbarcode_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BWIPP_POSTSCRIPTBARCODE_AVAILABLE


def bwipp_postscriptbarcode_memory_add(text: str, namespace: str = "bwipp_postscriptbarcode") -> str:
    """Store a note in the OKTIMAS memory layer under the bwipp/postscriptbarcode namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bwipp_postscriptbarcode_memory_search(query: str, namespace: str = "bwipp_postscriptbarcode", k: int = 3) -> list:
    """Search OKTIMAS memory for bwipp/postscriptbarcode notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bwipp_postscriptbarcode_get_info() -> dict:
    """Return bwipp/postscriptbarcode integration info for discovery/registry."""
    return {
        "name": "bwipp/postscriptbarcode",
        "repo": "https://github.com/bwipp/postscriptbarcode",
        "license": "unverified",
        "kind": "adapter",
        "available": _BWIPP_POSTSCRIPTBARCODE_AVAILABLE,
        "load_error": _BWIPP_POSTSCRIPTBARCODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bwipp_postscriptbarcode_available",
            "bwipp_postscriptbarcode_memory_add",
            "bwipp_postscriptbarcode_memory_search",
        ],
    }


__all__ = [
    "is_bwipp_postscriptbarcode_available",
    "bwipp_postscriptbarcode_memory_add",
    "bwipp_postscriptbarcode_memory_search",
    "bwipp_postscriptbarcode_get_info",
]

if _BWIPP_POSTSCRIPTBARCODE_AVAILABLE:
    _logger.info("bwipp/postscriptbarcode adapter configured")
else:
    _logger.debug("bwipp/postscriptbarcode adapter not configured")
