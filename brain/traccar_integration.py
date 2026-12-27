"""Traccar integration for OKTIMAS.

GPS tracking server REST API.
https://github.com/traccar/traccar

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TRACCAR_BASE_URL',)
_TRACCAR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TRACCAR_ENDPOINT = _val
        break
_TRACCAR_AVAILABLE = bool(_TRACCAR_ENDPOINT)
_TRACCAR_IMPORT_ERROR = None if _TRACCAR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Traccar adapter"
)


_logger = logging.getLogger("oktimas.traccar")


def is_traccar_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TRACCAR_AVAILABLE


def traccar_memory_add(text: str, namespace: str = "traccar") -> str:
    """Store a note in the OKTIMAS memory layer under the Traccar namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def traccar_memory_search(query: str, namespace: str = "traccar", k: int = 3) -> list:
    """Search OKTIMAS memory for Traccar notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def traccar_get_info() -> dict:
    """Return Traccar integration info for discovery/registry."""
    return {
        "name": "Traccar",
        "repo": "https://github.com/traccar/traccar",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _TRACCAR_AVAILABLE,
        "load_error": _TRACCAR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_traccar_available",
            "traccar_memory_add",
            "traccar_memory_search",
        ],
    }


__all__ = [
    "is_traccar_available",
    "traccar_memory_add",
    "traccar_memory_search",
    "traccar_get_info",
]

if _TRACCAR_AVAILABLE:
    _logger.info("Traccar adapter configured")
else:
    _logger.debug("Traccar adapter not configured")
