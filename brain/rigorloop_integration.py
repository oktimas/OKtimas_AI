"""RigorLoop integration for OKTIMAS.

RigorLoop (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ronikobrosly/rigorloop

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RIGORLOOP_URL',)
_RIGORLOOP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RIGORLOOP_ENDPOINT = _val
        break
_RIGORLOOP_AVAILABLE = bool(_RIGORLOOP_ENDPOINT)
_RIGORLOOP_IMPORT_ERROR = None if _RIGORLOOP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RigorLoop adapter"
)


_logger = logging.getLogger("oktimas.rigorloop")


def is_rigorloop_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RIGORLOOP_AVAILABLE


def rigorloop_memory_add(text: str, namespace: str = "rigorloop") -> str:
    """Store a note in the OKTIMAS memory layer under the RigorLoop namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rigorloop_memory_search(query: str, namespace: str = "rigorloop", k: int = 3) -> list:
    """Search OKTIMAS memory for RigorLoop notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rigorloop_get_info() -> dict:
    """Return RigorLoop integration info for discovery/registry."""
    return {
        "name": "RigorLoop",
        "repo": "https://github.com/ronikobrosly/rigorloop",
        "license": "unverified",
        "kind": "adapter",
        "available": _RIGORLOOP_AVAILABLE,
        "load_error": _RIGORLOOP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rigorloop_available",
            "rigorloop_memory_add",
            "rigorloop_memory_search",
        ],
    }


__all__ = [
    "is_rigorloop_available",
    "rigorloop_memory_add",
    "rigorloop_memory_search",
    "rigorloop_get_info",
]

if _RIGORLOOP_AVAILABLE:
    _logger.info("RigorLoop adapter configured")
else:
    _logger.debug("RigorLoop adapter not configured")
