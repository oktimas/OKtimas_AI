"""Envoy integration for OKTIMAS.

Envoy (unverified) [386] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/envoyproxy/envoy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ENVOY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ENVOY_ENDPOINT = _val
        break
_ENVOY_AVAILABLE = bool(_ENVOY_ENDPOINT)
_ENVOY_IMPORT_ERROR = None if _ENVOY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Envoy adapter"
)


_logger = logging.getLogger("oktimas.envoy")


def is_envoy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ENVOY_AVAILABLE


def envoy_memory_add(text: str, namespace: str = "envoy") -> str:
    """Store a note in the OKTIMAS memory layer under the Envoy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def envoy_memory_search(query: str, namespace: str = "envoy", k: int = 3) -> list:
    """Search OKTIMAS memory for Envoy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def envoy_get_info() -> dict:
    """Return Envoy integration info for discovery/registry."""
    return {
        "name": "Envoy",
        "repo": "https://github.com/envoyproxy/envoy",
        "license": "unverified",
        "kind": "adapter",
        "available": _ENVOY_AVAILABLE,
        "load_error": _ENVOY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_envoy_available",
            "envoy_memory_add",
            "envoy_memory_search",
        ],
    }


__all__ = [
    "is_envoy_available",
    "envoy_memory_add",
    "envoy_memory_search",
    "envoy_get_info",
]

if _ENVOY_AVAILABLE:
    _logger.info("Envoy adapter configured")
else:
    _logger.debug("Envoy adapter not configured")
