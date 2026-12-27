"""akshare integration for OKTIMAS.

akshare (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/akfamily/akshare

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AKSHARE_URL',)
_AKSHARE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AKSHARE_ENDPOINT = _val
        break
_AKSHARE_AVAILABLE = bool(_AKSHARE_ENDPOINT)
_AKSHARE_IMPORT_ERROR = None if _AKSHARE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the akshare adapter"
)


_logger = logging.getLogger("oktimas.akshare")


def is_akshare_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AKSHARE_AVAILABLE


def akshare_memory_add(text: str, namespace: str = "akshare") -> str:
    """Store a note in the OKTIMAS memory layer under the akshare namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def akshare_memory_search(query: str, namespace: str = "akshare", k: int = 3) -> list:
    """Search OKTIMAS memory for akshare notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def akshare_get_info() -> dict:
    """Return akshare integration info for discovery/registry."""
    return {
        "name": "akshare",
        "repo": "https://github.com/akfamily/akshare",
        "license": "unverified",
        "kind": "adapter",
        "available": _AKSHARE_AVAILABLE,
        "load_error": _AKSHARE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_akshare_available",
            "akshare_memory_add",
            "akshare_memory_search",
        ],
    }


__all__ = [
    "is_akshare_available",
    "akshare_memory_add",
    "akshare_memory_search",
    "akshare_get_info",
]

if _AKSHARE_AVAILABLE:
    _logger.info("akshare adapter configured")
else:
    _logger.debug("akshare adapter not configured")
