"""AutoHedge integration for OKTIMAS.

AutoHedge (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/autohedge/autoclaude-hedge

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUTOHEDGE_URL',)
_AUTOHEDGE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTOHEDGE_ENDPOINT = _val
        break
_AUTOHEDGE_AVAILABLE = bool(_AUTOHEDGE_ENDPOINT)
_AUTOHEDGE_IMPORT_ERROR = None if _AUTOHEDGE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AutoHedge adapter"
)


_logger = logging.getLogger("oktimas.autohedge")


def is_autohedge_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTOHEDGE_AVAILABLE


def autohedge_memory_add(text: str, namespace: str = "autohedge") -> str:
    """Store a note in the OKTIMAS memory layer under the AutoHedge namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def autohedge_memory_search(query: str, namespace: str = "autohedge", k: int = 3) -> list:
    """Search OKTIMAS memory for AutoHedge notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def autohedge_get_info() -> dict:
    """Return AutoHedge integration info for discovery/registry."""
    return {
        "name": "AutoHedge",
        "repo": "https://github.com/autohedge/autoclaude-hedge",
        "license": "unverified",
        "kind": "adapter",
        "available": _AUTOHEDGE_AVAILABLE,
        "load_error": _AUTOHEDGE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_autohedge_available",
            "autohedge_memory_add",
            "autohedge_memory_search",
        ],
    }


__all__ = [
    "is_autohedge_available",
    "autohedge_memory_add",
    "autohedge_memory_search",
    "autohedge_get_info",
]

if _AUTOHEDGE_AVAILABLE:
    _logger.info("AutoHedge adapter configured")
else:
    _logger.debug("AutoHedge adapter not configured")
