"""Plandex integration for OKTIMAS.

Plandex (unverified) [458] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/plandex-ai/plandex

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_PLANDEX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PLANDEX_ENDPOINT = _val
        break
_PLANDEX_AVAILABLE = bool(_PLANDEX_ENDPOINT)
_PLANDEX_IMPORT_ERROR = None if _PLANDEX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Plandex adapter"
)


_logger = logging.getLogger("oktimas.plandex")


def is_plandex_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PLANDEX_AVAILABLE


def plandex_memory_add(text: str, namespace: str = "plandex") -> str:
    """Store a note in the OKTIMAS memory layer under the Plandex namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def plandex_memory_search(query: str, namespace: str = "plandex", k: int = 3) -> list:
    """Search OKTIMAS memory for Plandex notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def plandex_get_info() -> dict:
    """Return Plandex integration info for discovery/registry."""
    return {
        "name": "Plandex",
        "repo": "https://github.com/plandex-ai/plandex",
        "license": "unverified",
        "kind": "adapter",
        "available": _PLANDEX_AVAILABLE,
        "load_error": _PLANDEX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_plandex_available",
            "plandex_memory_add",
            "plandex_memory_search",
        ],
    }


__all__ = [
    "is_plandex_available",
    "plandex_memory_add",
    "plandex_memory_search",
    "plandex_get_info",
]

if _PLANDEX_AVAILABLE:
    _logger.info("Plandex adapter configured")
else:
    _logger.debug("Plandex adapter not configured")
