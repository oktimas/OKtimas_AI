"""rippled integration for OKTIMAS.

rippled (unverified) [499] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/XRPLF/rippled

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RIPPLED_URL',)
_RIPPLED_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RIPPLED_ENDPOINT = _val
        break
_RIPPLED_AVAILABLE = bool(_RIPPLED_ENDPOINT)
_RIPPLED_IMPORT_ERROR = None if _RIPPLED_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the rippled adapter"
)


_logger = logging.getLogger("oktimas.rippled")


def is_rippled_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RIPPLED_AVAILABLE


def rippled_memory_add(text: str, namespace: str = "rippled") -> str:
    """Store a note in the OKTIMAS memory layer under the rippled namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rippled_memory_search(query: str, namespace: str = "rippled", k: int = 3) -> list:
    """Search OKTIMAS memory for rippled notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rippled_get_info() -> dict:
    """Return rippled integration info for discovery/registry."""
    return {
        "name": "rippled",
        "repo": "https://github.com/XRPLF/rippled",
        "license": "unverified",
        "kind": "adapter",
        "available": _RIPPLED_AVAILABLE,
        "load_error": _RIPPLED_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rippled_available",
            "rippled_memory_add",
            "rippled_memory_search",
        ],
    }


__all__ = [
    "is_rippled_available",
    "rippled_memory_add",
    "rippled_memory_search",
    "rippled_get_info",
]

if _RIPPLED_AVAILABLE:
    _logger.info("rippled adapter configured")
else:
    _logger.debug("rippled adapter not configured")
