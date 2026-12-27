"""Rancher integration for OKTIMAS.

Rancher (unverified) [405] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rancher/rancher

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_RANCHER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RANCHER_ENDPOINT = _val
        break
_RANCHER_AVAILABLE = bool(_RANCHER_ENDPOINT)
_RANCHER_IMPORT_ERROR = None if _RANCHER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Rancher adapter"
)


_logger = logging.getLogger("oktimas.rancher")


def is_rancher_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RANCHER_AVAILABLE


def rancher_memory_add(text: str, namespace: str = "rancher") -> str:
    """Store a note in the OKTIMAS memory layer under the Rancher namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rancher_memory_search(query: str, namespace: str = "rancher", k: int = 3) -> list:
    """Search OKTIMAS memory for Rancher notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rancher_get_info() -> dict:
    """Return Rancher integration info for discovery/registry."""
    return {
        "name": "Rancher",
        "repo": "https://github.com/rancher/rancher",
        "license": "unverified",
        "kind": "adapter",
        "available": _RANCHER_AVAILABLE,
        "load_error": _RANCHER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rancher_available",
            "rancher_memory_add",
            "rancher_memory_search",
        ],
    }


__all__ = [
    "is_rancher_available",
    "rancher_memory_add",
    "rancher_memory_search",
    "rancher_get_info",
]

if _RANCHER_AVAILABLE:
    _logger.info("Rancher adapter configured")
else:
    _logger.debug("Rancher adapter not configured")
