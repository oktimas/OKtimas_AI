"""openboa integration for OKTIMAS.

openboa (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openboa-ai/openboa

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENBOA_URL',)
_OPENBOA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENBOA_ENDPOINT = _val
        break
_OPENBOA_AVAILABLE = bool(_OPENBOA_ENDPOINT)
_OPENBOA_IMPORT_ERROR = None if _OPENBOA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openboa adapter"
)


_logger = logging.getLogger("oktimas.openboa")


def is_openboa_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENBOA_AVAILABLE


def openboa_memory_add(text: str, namespace: str = "openboa") -> str:
    """Store a note in the OKTIMAS memory layer under the openboa namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openboa_memory_search(query: str, namespace: str = "openboa", k: int = 3) -> list:
    """Search OKTIMAS memory for openboa notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openboa_get_info() -> dict:
    """Return openboa integration info for discovery/registry."""
    return {
        "name": "openboa",
        "repo": "https://github.com/openboa-ai/openboa",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENBOA_AVAILABLE,
        "load_error": _OPENBOA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openboa_available",
            "openboa_memory_add",
            "openboa_memory_search",
        ],
    }


__all__ = [
    "is_openboa_available",
    "openboa_memory_add",
    "openboa_memory_search",
    "openboa_get_info",
]

if _OPENBOA_AVAILABLE:
    _logger.info("openboa adapter configured")
else:
    _logger.debug("openboa adapter not configured")
