"""strix integration for OKTIMAS.

strix (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/usestrix/strix

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STRIX_URL',)
_STRIX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STRIX_ENDPOINT = _val
        break
_STRIX_AVAILABLE = bool(_STRIX_ENDPOINT)
_STRIX_IMPORT_ERROR = None if _STRIX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the strix adapter"
)


_logger = logging.getLogger("oktimas.strix")


def is_strix_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STRIX_AVAILABLE


def strix_memory_add(text: str, namespace: str = "strix") -> str:
    """Store a note in the OKTIMAS memory layer under the strix namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def strix_memory_search(query: str, namespace: str = "strix", k: int = 3) -> list:
    """Search OKTIMAS memory for strix notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def strix_get_info() -> dict:
    """Return strix integration info for discovery/registry."""
    return {
        "name": "strix",
        "repo": "https://github.com/usestrix/strix",
        "license": "unverified",
        "kind": "adapter",
        "available": _STRIX_AVAILABLE,
        "load_error": _STRIX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_strix_available",
            "strix_memory_add",
            "strix_memory_search",
        ],
    }


__all__ = [
    "is_strix_available",
    "strix_memory_add",
    "strix_memory_search",
    "strix_get_info",
]

if _STRIX_AVAILABLE:
    _logger.info("strix adapter configured")
else:
    _logger.debug("strix adapter not configured")
