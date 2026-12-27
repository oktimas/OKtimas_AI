"""kruland2607/squid integration for OKTIMAS.

kruland2607/squid (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kruland2607/squid

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KRULAND2607_SQUID_URL',)
_KRULAND2607_SQUID_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KRULAND2607_SQUID_ENDPOINT = _val
        break
_KRULAND2607_SQUID_AVAILABLE = bool(_KRULAND2607_SQUID_ENDPOINT)
_KRULAND2607_SQUID_IMPORT_ERROR = None if _KRULAND2607_SQUID_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kruland2607/squid adapter"
)


_logger = logging.getLogger("oktimas.kruland2607_squid")


def is_kruland2607_squid_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KRULAND2607_SQUID_AVAILABLE


def kruland2607_squid_memory_add(text: str, namespace: str = "kruland2607_squid") -> str:
    """Store a note in the OKTIMAS memory layer under the kruland2607/squid namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kruland2607_squid_memory_search(query: str, namespace: str = "kruland2607_squid", k: int = 3) -> list:
    """Search OKTIMAS memory for kruland2607/squid notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kruland2607_squid_get_info() -> dict:
    """Return kruland2607/squid integration info for discovery/registry."""
    return {
        "name": "kruland2607/squid",
        "repo": "https://github.com/kruland2607/squid",
        "license": "unverified",
        "kind": "adapter",
        "available": _KRULAND2607_SQUID_AVAILABLE,
        "load_error": _KRULAND2607_SQUID_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kruland2607_squid_available",
            "kruland2607_squid_memory_add",
            "kruland2607_squid_memory_search",
        ],
    }


__all__ = [
    "is_kruland2607_squid_available",
    "kruland2607_squid_memory_add",
    "kruland2607_squid_memory_search",
    "kruland2607_squid_get_info",
]

if _KRULAND2607_SQUID_AVAILABLE:
    _logger.info("kruland2607/squid adapter configured")
else:
    _logger.debug("kruland2607/squid adapter not configured")
