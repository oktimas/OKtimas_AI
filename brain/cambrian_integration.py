"""Cambrian integration for OKTIMAS.

Cambrian (unverified) [96] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cambrian-mllm/cambrian

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CAMBRIAN_URL',)
_CAMBRIAN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CAMBRIAN_ENDPOINT = _val
        break
_CAMBRIAN_AVAILABLE = bool(_CAMBRIAN_ENDPOINT)
_CAMBRIAN_IMPORT_ERROR = None if _CAMBRIAN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Cambrian adapter"
)


_logger = logging.getLogger("oktimas.cambrian")


def is_cambrian_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CAMBRIAN_AVAILABLE


def cambrian_memory_add(text: str, namespace: str = "cambrian") -> str:
    """Store a note in the OKTIMAS memory layer under the Cambrian namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cambrian_memory_search(query: str, namespace: str = "cambrian", k: int = 3) -> list:
    """Search OKTIMAS memory for Cambrian notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cambrian_get_info() -> dict:
    """Return Cambrian integration info for discovery/registry."""
    return {
        "name": "Cambrian",
        "repo": "https://github.com/cambrian-mllm/cambrian",
        "license": "unverified",
        "kind": "adapter",
        "available": _CAMBRIAN_AVAILABLE,
        "load_error": _CAMBRIAN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cambrian_available",
            "cambrian_memory_add",
            "cambrian_memory_search",
        ],
    }


__all__ = [
    "is_cambrian_available",
    "cambrian_memory_add",
    "cambrian_memory_search",
    "cambrian_get_info",
]

if _CAMBRIAN_AVAILABLE:
    _logger.info("Cambrian adapter configured")
else:
    _logger.debug("Cambrian adapter not configured")
