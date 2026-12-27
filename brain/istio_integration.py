"""Istio integration for OKTIMAS.

Istio (unverified) [385] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/istio/istio

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ISTIO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ISTIO_ENDPOINT = _val
        break
_ISTIO_AVAILABLE = bool(_ISTIO_ENDPOINT)
_ISTIO_IMPORT_ERROR = None if _ISTIO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Istio adapter"
)


_logger = logging.getLogger("oktimas.istio")


def is_istio_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ISTIO_AVAILABLE


def istio_memory_add(text: str, namespace: str = "istio") -> str:
    """Store a note in the OKTIMAS memory layer under the Istio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def istio_memory_search(query: str, namespace: str = "istio", k: int = 3) -> list:
    """Search OKTIMAS memory for Istio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def istio_get_info() -> dict:
    """Return Istio integration info for discovery/registry."""
    return {
        "name": "Istio",
        "repo": "https://github.com/istio/istio",
        "license": "unverified",
        "kind": "adapter",
        "available": _ISTIO_AVAILABLE,
        "load_error": _ISTIO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_istio_available",
            "istio_memory_add",
            "istio_memory_search",
        ],
    }


__all__ = [
    "is_istio_available",
    "istio_memory_add",
    "istio_memory_search",
    "istio_get_info",
]

if _ISTIO_AVAILABLE:
    _logger.info("Istio adapter configured")
else:
    _logger.debug("Istio adapter not configured")
