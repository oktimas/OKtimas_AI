"""jev-ultrafast integration for OKTIMAS.

jev-ultrafast (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/browser-use/jev-ultrafast

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JEV_ULTRAFAST_URL',)
_JEV_ULTRAFAST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JEV_ULTRAFAST_ENDPOINT = _val
        break
_JEV_ULTRAFAST_AVAILABLE = bool(_JEV_ULTRAFAST_ENDPOINT)
_JEV_ULTRAFAST_IMPORT_ERROR = None if _JEV_ULTRAFAST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the jev-ultrafast adapter"
)


_logger = logging.getLogger("oktimas.jev_ultrafast")


def is_jev_ultrafast_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JEV_ULTRAFAST_AVAILABLE


def jev_ultrafast_memory_add(text: str, namespace: str = "jev_ultrafast") -> str:
    """Store a note in the OKTIMAS memory layer under the jev-ultrafast namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jev_ultrafast_memory_search(query: str, namespace: str = "jev_ultrafast", k: int = 3) -> list:
    """Search OKTIMAS memory for jev-ultrafast notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jev_ultrafast_get_info() -> dict:
    """Return jev-ultrafast integration info for discovery/registry."""
    return {
        "name": "jev-ultrafast",
        "repo": "https://github.com/browser-use/jev-ultrafast",
        "license": "unverified",
        "kind": "adapter",
        "available": _JEV_ULTRAFAST_AVAILABLE,
        "load_error": _JEV_ULTRAFAST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jev_ultrafast_available",
            "jev_ultrafast_memory_add",
            "jev_ultrafast_memory_search",
        ],
    }


__all__ = [
    "is_jev_ultrafast_available",
    "jev_ultrafast_memory_add",
    "jev_ultrafast_memory_search",
    "jev_ultrafast_get_info",
]

if _JEV_ULTRAFAST_AVAILABLE:
    _logger.info("jev-ultrafast adapter configured")
else:
    _logger.debug("jev-ultrafast adapter not configured")
