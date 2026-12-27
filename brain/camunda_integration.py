"""Camunda integration for OKTIMAS.

Camunda (unverified) [559] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/camunda/camunda

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CAMUNDA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CAMUNDA_ENDPOINT = _val
        break
_CAMUNDA_AVAILABLE = bool(_CAMUNDA_ENDPOINT)
_CAMUNDA_IMPORT_ERROR = None if _CAMUNDA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Camunda adapter"
)


_logger = logging.getLogger("oktimas.camunda")


def is_camunda_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CAMUNDA_AVAILABLE


def camunda_memory_add(text: str, namespace: str = "camunda") -> str:
    """Store a note in the OKTIMAS memory layer under the Camunda namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def camunda_memory_search(query: str, namespace: str = "camunda", k: int = 3) -> list:
    """Search OKTIMAS memory for Camunda notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def camunda_get_info() -> dict:
    """Return Camunda integration info for discovery/registry."""
    return {
        "name": "Camunda",
        "repo": "https://github.com/camunda/camunda",
        "license": "unverified",
        "kind": "adapter",
        "available": _CAMUNDA_AVAILABLE,
        "load_error": _CAMUNDA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_camunda_available",
            "camunda_memory_add",
            "camunda_memory_search",
        ],
    }


__all__ = [
    "is_camunda_available",
    "camunda_memory_add",
    "camunda_memory_search",
    "camunda_get_info",
]

if _CAMUNDA_AVAILABLE:
    _logger.info("Camunda adapter configured")
else:
    _logger.debug("Camunda adapter not configured")
