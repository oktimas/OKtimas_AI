"""keepa integration for OKTIMAS.

keepa (unverified) [1618] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/keepacom/api-backend

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_API_BACKEND_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _API_BACKEND_ENDPOINT = _val
        break
_API_BACKEND_AVAILABLE = bool(_API_BACKEND_ENDPOINT)
_API_BACKEND_IMPORT_ERROR = None if _API_BACKEND_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the keepa adapter"
)


_logger = logging.getLogger("oktimas.api_backend")


def is_api_backend_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _API_BACKEND_AVAILABLE


def api_backend_memory_add(text: str, namespace: str = "api_backend") -> str:
    """Store a note in the OKTIMAS memory layer under the keepa namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def api_backend_memory_search(query: str, namespace: str = "api_backend", k: int = 3) -> list:
    """Search OKTIMAS memory for keepa notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def api_backend_get_info() -> dict:
    """Return keepa integration info for discovery/registry."""
    return {
        "name": "keepa",
        "repo": "https://github.com/keepacom/api-backend",
        "license": "unverified",
        "kind": "adapter",
        "available": _API_BACKEND_AVAILABLE,
        "load_error": _API_BACKEND_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_api_backend_available",
            "api_backend_memory_add",
            "api_backend_memory_search",
        ],
    }


__all__ = [
    "is_api_backend_available",
    "api_backend_memory_add",
    "api_backend_memory_search",
    "api_backend_get_info",
]

if _API_BACKEND_AVAILABLE:
    _logger.info("keepa adapter configured")
else:
    _logger.debug("keepa adapter not configured")
