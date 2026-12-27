"""stephenmcd/mezzanine integration for OKTIMAS.

stephenmcd/mezzanine (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/stephenmcd/mezzanine

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STEPHENMCD_MEZZANINE_URL',)
_STEPHENMCD_MEZZANINE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STEPHENMCD_MEZZANINE_ENDPOINT = _val
        break
_STEPHENMCD_MEZZANINE_AVAILABLE = bool(_STEPHENMCD_MEZZANINE_ENDPOINT)
_STEPHENMCD_MEZZANINE_IMPORT_ERROR = None if _STEPHENMCD_MEZZANINE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the stephenmcd/mezzanine adapter"
)


_logger = logging.getLogger("oktimas.stephenmcd_mezzanine")


def is_stephenmcd_mezzanine_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STEPHENMCD_MEZZANINE_AVAILABLE


def stephenmcd_mezzanine_memory_add(text: str, namespace: str = "stephenmcd_mezzanine") -> str:
    """Store a note in the OKTIMAS memory layer under the stephenmcd/mezzanine namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def stephenmcd_mezzanine_memory_search(query: str, namespace: str = "stephenmcd_mezzanine", k: int = 3) -> list:
    """Search OKTIMAS memory for stephenmcd/mezzanine notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def stephenmcd_mezzanine_get_info() -> dict:
    """Return stephenmcd/mezzanine integration info for discovery/registry."""
    return {
        "name": "stephenmcd/mezzanine",
        "repo": "https://github.com/stephenmcd/mezzanine",
        "license": "unverified",
        "kind": "adapter",
        "available": _STEPHENMCD_MEZZANINE_AVAILABLE,
        "load_error": _STEPHENMCD_MEZZANINE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_stephenmcd_mezzanine_available",
            "stephenmcd_mezzanine_memory_add",
            "stephenmcd_mezzanine_memory_search",
        ],
    }


__all__ = [
    "is_stephenmcd_mezzanine_available",
    "stephenmcd_mezzanine_memory_add",
    "stephenmcd_mezzanine_memory_search",
    "stephenmcd_mezzanine_get_info",
]

if _STEPHENMCD_MEZZANINE_AVAILABLE:
    _logger.info("stephenmcd/mezzanine adapter configured")
else:
    _logger.debug("stephenmcd/mezzanine adapter not configured")
