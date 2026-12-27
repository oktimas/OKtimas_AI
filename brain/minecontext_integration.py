"""MineContext integration for OKTIMAS.

MineContext (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/volcengine/MineContext

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MINECONTEXT_URL',)
_MINECONTEXT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MINECONTEXT_ENDPOINT = _val
        break
_MINECONTEXT_AVAILABLE = bool(_MINECONTEXT_ENDPOINT)
_MINECONTEXT_IMPORT_ERROR = None if _MINECONTEXT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MineContext adapter"
)


_logger = logging.getLogger("oktimas.minecontext")


def is_minecontext_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MINECONTEXT_AVAILABLE


def minecontext_memory_add(text: str, namespace: str = "minecontext") -> str:
    """Store a note in the OKTIMAS memory layer under the MineContext namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def minecontext_memory_search(query: str, namespace: str = "minecontext", k: int = 3) -> list:
    """Search OKTIMAS memory for MineContext notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def minecontext_get_info() -> dict:
    """Return MineContext integration info for discovery/registry."""
    return {
        "name": "MineContext",
        "repo": "https://github.com/volcengine/MineContext",
        "license": "unverified",
        "kind": "adapter",
        "available": _MINECONTEXT_AVAILABLE,
        "load_error": _MINECONTEXT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_minecontext_available",
            "minecontext_memory_add",
            "minecontext_memory_search",
        ],
    }


__all__ = [
    "is_minecontext_available",
    "minecontext_memory_add",
    "minecontext_memory_search",
    "minecontext_get_info",
]

if _MINECONTEXT_AVAILABLE:
    _logger.info("MineContext adapter configured")
else:
    _logger.debug("MineContext adapter not configured")
