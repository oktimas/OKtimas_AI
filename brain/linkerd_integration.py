"""Linkerd integration for OKTIMAS.

Linkerd (unverified) [383] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/linkerd/linkerd2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LINKERD_URL',)
_LINKERD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LINKERD_ENDPOINT = _val
        break
_LINKERD_AVAILABLE = bool(_LINKERD_ENDPOINT)
_LINKERD_IMPORT_ERROR = None if _LINKERD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Linkerd adapter"
)


_logger = logging.getLogger("oktimas.linkerd")


def is_linkerd_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LINKERD_AVAILABLE


def linkerd_memory_add(text: str, namespace: str = "linkerd") -> str:
    """Store a note in the OKTIMAS memory layer under the Linkerd namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def linkerd_memory_search(query: str, namespace: str = "linkerd", k: int = 3) -> list:
    """Search OKTIMAS memory for Linkerd notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def linkerd_get_info() -> dict:
    """Return Linkerd integration info for discovery/registry."""
    return {
        "name": "Linkerd",
        "repo": "https://github.com/linkerd/linkerd2",
        "license": "unverified",
        "kind": "adapter",
        "available": _LINKERD_AVAILABLE,
        "load_error": _LINKERD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_linkerd_available",
            "linkerd_memory_add",
            "linkerd_memory_search",
        ],
    }


__all__ = [
    "is_linkerd_available",
    "linkerd_memory_add",
    "linkerd_memory_search",
    "linkerd_get_info",
]

if _LINKERD_AVAILABLE:
    _logger.info("Linkerd adapter configured")
else:
    _logger.debug("Linkerd adapter not configured")
