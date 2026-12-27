"""tenpy/tenpy integration for OKTIMAS.

tenpy/tenpy (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tenpy/tenpy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TENPY_TENPY_URL',)
_TENPY_TENPY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TENPY_TENPY_ENDPOINT = _val
        break
_TENPY_TENPY_AVAILABLE = bool(_TENPY_TENPY_ENDPOINT)
_TENPY_TENPY_IMPORT_ERROR = None if _TENPY_TENPY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tenpy/tenpy adapter"
)


_logger = logging.getLogger("oktimas.tenpy_tenpy")


def is_tenpy_tenpy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TENPY_TENPY_AVAILABLE


def tenpy_tenpy_memory_add(text: str, namespace: str = "tenpy_tenpy") -> str:
    """Store a note in the OKTIMAS memory layer under the tenpy/tenpy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tenpy_tenpy_memory_search(query: str, namespace: str = "tenpy_tenpy", k: int = 3) -> list:
    """Search OKTIMAS memory for tenpy/tenpy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tenpy_tenpy_get_info() -> dict:
    """Return tenpy/tenpy integration info for discovery/registry."""
    return {
        "name": "tenpy/tenpy",
        "repo": "https://github.com/tenpy/tenpy",
        "license": "unverified",
        "kind": "adapter",
        "available": _TENPY_TENPY_AVAILABLE,
        "load_error": _TENPY_TENPY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tenpy_tenpy_available",
            "tenpy_tenpy_memory_add",
            "tenpy_tenpy_memory_search",
        ],
    }


__all__ = [
    "is_tenpy_tenpy_available",
    "tenpy_tenpy_memory_add",
    "tenpy_tenpy_memory_search",
    "tenpy_tenpy_get_info",
]

if _TENPY_TENPY_AVAILABLE:
    _logger.info("tenpy/tenpy adapter configured")
else:
    _logger.debug("tenpy/tenpy adapter not configured")
