"""goaccess integration for OKTIMAS.

goaccess (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/allinurl/goaccess

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GOACCESS_URL',)
_GOACCESS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GOACCESS_ENDPOINT = _val
        break
_GOACCESS_AVAILABLE = bool(_GOACCESS_ENDPOINT)
_GOACCESS_IMPORT_ERROR = None if _GOACCESS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the goaccess adapter"
)


_logger = logging.getLogger("oktimas.goaccess")


def is_goaccess_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GOACCESS_AVAILABLE


def goaccess_memory_add(text: str, namespace: str = "goaccess") -> str:
    """Store a note in the OKTIMAS memory layer under the goaccess namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def goaccess_memory_search(query: str, namespace: str = "goaccess", k: int = 3) -> list:
    """Search OKTIMAS memory for goaccess notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def goaccess_get_info() -> dict:
    """Return goaccess integration info for discovery/registry."""
    return {
        "name": "goaccess",
        "repo": "https://github.com/allinurl/goaccess",
        "license": "unverified",
        "kind": "adapter",
        "available": _GOACCESS_AVAILABLE,
        "load_error": _GOACCESS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_goaccess_available",
            "goaccess_memory_add",
            "goaccess_memory_search",
        ],
    }


__all__ = [
    "is_goaccess_available",
    "goaccess_memory_add",
    "goaccess_memory_search",
    "goaccess_get_info",
]

if _GOACCESS_AVAILABLE:
    _logger.info("goaccess adapter configured")
else:
    _logger.debug("goaccess adapter not configured")
