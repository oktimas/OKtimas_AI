"""Zod integration for OKTIMAS.

Zod (unverified) [502] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/colinhacks/zod

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ZOD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZOD_ENDPOINT = _val
        break
_ZOD_AVAILABLE = bool(_ZOD_ENDPOINT)
_ZOD_IMPORT_ERROR = None if _ZOD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Zod adapter"
)


_logger = logging.getLogger("oktimas.zod")


def is_zod_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZOD_AVAILABLE


def zod_memory_add(text: str, namespace: str = "zod") -> str:
    """Store a note in the OKTIMAS memory layer under the Zod namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zod_memory_search(query: str, namespace: str = "zod", k: int = 3) -> list:
    """Search OKTIMAS memory for Zod notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zod_get_info() -> dict:
    """Return Zod integration info for discovery/registry."""
    return {
        "name": "Zod",
        "repo": "https://github.com/colinhacks/zod",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZOD_AVAILABLE,
        "load_error": _ZOD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zod_available",
            "zod_memory_add",
            "zod_memory_search",
        ],
    }


__all__ = [
    "is_zod_available",
    "zod_memory_add",
    "zod_memory_search",
    "zod_get_info",
]

if _ZOD_AVAILABLE:
    _logger.info("Zod adapter configured")
else:
    _logger.debug("Zod adapter not configured")
