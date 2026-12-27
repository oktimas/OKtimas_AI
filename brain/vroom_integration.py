"""VROOM integration for OKTIMAS.

Vehicle routing optimisation server.
https://github.com/VROOM-Project/vroom

License: BSD-2-Clause. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VROOM_BASE_URL',)
_VROOM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VROOM_ENDPOINT = _val
        break
_VROOM_AVAILABLE = bool(_VROOM_ENDPOINT)
_VROOM_IMPORT_ERROR = None if _VROOM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the VROOM adapter"
)


_logger = logging.getLogger("oktimas.vroom")


def is_vroom_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VROOM_AVAILABLE


def vroom_memory_add(text: str, namespace: str = "vroom") -> str:
    """Store a note in the OKTIMAS memory layer under the VROOM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vroom_memory_search(query: str, namespace: str = "vroom", k: int = 3) -> list:
    """Search OKTIMAS memory for VROOM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vroom_get_info() -> dict:
    """Return VROOM integration info for discovery/registry."""
    return {
        "name": "VROOM",
        "repo": "https://github.com/VROOM-Project/vroom",
        "license": "BSD-2-Clause",
        "kind": "adapter",
        "available": _VROOM_AVAILABLE,
        "load_error": _VROOM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vroom_available",
            "vroom_memory_add",
            "vroom_memory_search",
        ],
    }


__all__ = [
    "is_vroom_available",
    "vroom_memory_add",
    "vroom_memory_search",
    "vroom_get_info",
]

if _VROOM_AVAILABLE:
    _logger.info("VROOM adapter configured")
else:
    _logger.debug("VROOM adapter not configured")
