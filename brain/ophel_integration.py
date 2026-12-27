"""ophel integration for OKTIMAS.

ophel (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/urzeye/ophel

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPHEL_URL',)
_OPHEL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPHEL_ENDPOINT = _val
        break
_OPHEL_AVAILABLE = bool(_OPHEL_ENDPOINT)
_OPHEL_IMPORT_ERROR = None if _OPHEL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ophel adapter"
)


_logger = logging.getLogger("oktimas.ophel")


def is_ophel_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPHEL_AVAILABLE


def ophel_memory_add(text: str, namespace: str = "ophel") -> str:
    """Store a note in the OKTIMAS memory layer under the ophel namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ophel_memory_search(query: str, namespace: str = "ophel", k: int = 3) -> list:
    """Search OKTIMAS memory for ophel notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ophel_get_info() -> dict:
    """Return ophel integration info for discovery/registry."""
    return {
        "name": "ophel",
        "repo": "https://github.com/urzeye/ophel",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPHEL_AVAILABLE,
        "load_error": _OPHEL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ophel_available",
            "ophel_memory_add",
            "ophel_memory_search",
        ],
    }


__all__ = [
    "is_ophel_available",
    "ophel_memory_add",
    "ophel_memory_search",
    "ophel_get_info",
]

if _OPHEL_AVAILABLE:
    _logger.info("ophel adapter configured")
else:
    _logger.debug("ophel adapter not configured")
