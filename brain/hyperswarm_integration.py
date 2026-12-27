"""Hyperswarm integration for OKTIMAS.

Hyperswarm (unverified) [251] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/holepunchto/hyperswarm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HYPERSWARM_URL',)
_HYPERSWARM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HYPERSWARM_ENDPOINT = _val
        break
_HYPERSWARM_AVAILABLE = bool(_HYPERSWARM_ENDPOINT)
_HYPERSWARM_IMPORT_ERROR = None if _HYPERSWARM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Hyperswarm adapter"
)


_logger = logging.getLogger("oktimas.hyperswarm")


def is_hyperswarm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HYPERSWARM_AVAILABLE


def hyperswarm_memory_add(text: str, namespace: str = "hyperswarm") -> str:
    """Store a note in the OKTIMAS memory layer under the Hyperswarm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hyperswarm_memory_search(query: str, namespace: str = "hyperswarm", k: int = 3) -> list:
    """Search OKTIMAS memory for Hyperswarm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hyperswarm_get_info() -> dict:
    """Return Hyperswarm integration info for discovery/registry."""
    return {
        "name": "Hyperswarm",
        "repo": "https://github.com/holepunchto/hyperswarm",
        "license": "unverified",
        "kind": "adapter",
        "available": _HYPERSWARM_AVAILABLE,
        "load_error": _HYPERSWARM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hyperswarm_available",
            "hyperswarm_memory_add",
            "hyperswarm_memory_search",
        ],
    }


__all__ = [
    "is_hyperswarm_available",
    "hyperswarm_memory_add",
    "hyperswarm_memory_search",
    "hyperswarm_get_info",
]

if _HYPERSWARM_AVAILABLE:
    _logger.info("Hyperswarm adapter configured")
else:
    _logger.debug("Hyperswarm adapter not configured")
