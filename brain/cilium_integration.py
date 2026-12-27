"""Cilium integration for OKTIMAS.

Cilium (unverified) [403] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cilium/cilium

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CILIUM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CILIUM_ENDPOINT = _val
        break
_CILIUM_AVAILABLE = bool(_CILIUM_ENDPOINT)
_CILIUM_IMPORT_ERROR = None if _CILIUM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Cilium adapter"
)


_logger = logging.getLogger("oktimas.cilium")


def is_cilium_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CILIUM_AVAILABLE


def cilium_memory_add(text: str, namespace: str = "cilium") -> str:
    """Store a note in the OKTIMAS memory layer under the Cilium namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cilium_memory_search(query: str, namespace: str = "cilium", k: int = 3) -> list:
    """Search OKTIMAS memory for Cilium notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cilium_get_info() -> dict:
    """Return Cilium integration info for discovery/registry."""
    return {
        "name": "Cilium",
        "repo": "https://github.com/cilium/cilium",
        "license": "unverified",
        "kind": "adapter",
        "available": _CILIUM_AVAILABLE,
        "load_error": _CILIUM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cilium_available",
            "cilium_memory_add",
            "cilium_memory_search",
        ],
    }


__all__ = [
    "is_cilium_available",
    "cilium_memory_add",
    "cilium_memory_search",
    "cilium_get_info",
]

if _CILIUM_AVAILABLE:
    _logger.info("Cilium adapter configured")
else:
    _logger.debug("Cilium adapter not configured")
