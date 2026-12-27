"""ccstatusline integration for OKTIMAS.

ccstatusline (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sirmalloc/ccstatusline

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CCSTATUSLINE_URL',)
_CCSTATUSLINE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CCSTATUSLINE_ENDPOINT = _val
        break
_CCSTATUSLINE_AVAILABLE = bool(_CCSTATUSLINE_ENDPOINT)
_CCSTATUSLINE_IMPORT_ERROR = None if _CCSTATUSLINE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ccstatusline adapter"
)


_logger = logging.getLogger("oktimas.ccstatusline")


def is_ccstatusline_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CCSTATUSLINE_AVAILABLE


def ccstatusline_memory_add(text: str, namespace: str = "ccstatusline") -> str:
    """Store a note in the OKTIMAS memory layer under the ccstatusline namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ccstatusline_memory_search(query: str, namespace: str = "ccstatusline", k: int = 3) -> list:
    """Search OKTIMAS memory for ccstatusline notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ccstatusline_get_info() -> dict:
    """Return ccstatusline integration info for discovery/registry."""
    return {
        "name": "ccstatusline",
        "repo": "https://github.com/sirmalloc/ccstatusline",
        "license": "unverified",
        "kind": "adapter",
        "available": _CCSTATUSLINE_AVAILABLE,
        "load_error": _CCSTATUSLINE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ccstatusline_available",
            "ccstatusline_memory_add",
            "ccstatusline_memory_search",
        ],
    }


__all__ = [
    "is_ccstatusline_available",
    "ccstatusline_memory_add",
    "ccstatusline_memory_search",
    "ccstatusline_get_info",
]

if _CCSTATUSLINE_AVAILABLE:
    _logger.info("ccstatusline adapter configured")
else:
    _logger.debug("ccstatusline adapter not configured")
