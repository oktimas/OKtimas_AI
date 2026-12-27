"""LuminanceHDR/LuminanceHDR integration for OKTIMAS.

LuminanceHDR/LuminanceHDR (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/LuminanceHDR/LuminanceHDR

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LUMINANCEHDR_LUMINANCEHDR_URL',)
_LUMINANCEHDR_LUMINANCEHDR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LUMINANCEHDR_LUMINANCEHDR_ENDPOINT = _val
        break
_LUMINANCEHDR_LUMINANCEHDR_AVAILABLE = bool(_LUMINANCEHDR_LUMINANCEHDR_ENDPOINT)
_LUMINANCEHDR_LUMINANCEHDR_IMPORT_ERROR = None if _LUMINANCEHDR_LUMINANCEHDR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LuminanceHDR/LuminanceHDR adapter"
)


_logger = logging.getLogger("oktimas.luminancehdr_luminancehdr")


def is_luminancehdr_luminancehdr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LUMINANCEHDR_LUMINANCEHDR_AVAILABLE


def luminancehdr_luminancehdr_memory_add(text: str, namespace: str = "luminancehdr_luminancehdr") -> str:
    """Store a note in the OKTIMAS memory layer under the LuminanceHDR/LuminanceHDR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def luminancehdr_luminancehdr_memory_search(query: str, namespace: str = "luminancehdr_luminancehdr", k: int = 3) -> list:
    """Search OKTIMAS memory for LuminanceHDR/LuminanceHDR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def luminancehdr_luminancehdr_get_info() -> dict:
    """Return LuminanceHDR/LuminanceHDR integration info for discovery/registry."""
    return {
        "name": "LuminanceHDR/LuminanceHDR",
        "repo": "https://github.com/LuminanceHDR/LuminanceHDR",
        "license": "unverified",
        "kind": "adapter",
        "available": _LUMINANCEHDR_LUMINANCEHDR_AVAILABLE,
        "load_error": _LUMINANCEHDR_LUMINANCEHDR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_luminancehdr_luminancehdr_available",
            "luminancehdr_luminancehdr_memory_add",
            "luminancehdr_luminancehdr_memory_search",
        ],
    }


__all__ = [
    "is_luminancehdr_luminancehdr_available",
    "luminancehdr_luminancehdr_memory_add",
    "luminancehdr_luminancehdr_memory_search",
    "luminancehdr_luminancehdr_get_info",
]

if _LUMINANCEHDR_LUMINANCEHDR_AVAILABLE:
    _logger.info("LuminanceHDR/LuminanceHDR adapter configured")
else:
    _logger.debug("LuminanceHDR/LuminanceHDR adapter not configured")
