"""new-api integration for OKTIMAS.

new-api (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/QuantumNous/new-api

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NEW_API_URL',)
_NEW_API_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NEW_API_ENDPOINT = _val
        break
_NEW_API_AVAILABLE = bool(_NEW_API_ENDPOINT)
_NEW_API_IMPORT_ERROR = None if _NEW_API_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the new-api adapter"
)


_logger = logging.getLogger("oktimas.new_api")


def is_new_api_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NEW_API_AVAILABLE


def new_api_memory_add(text: str, namespace: str = "new_api") -> str:
    """Store a note in the OKTIMAS memory layer under the new-api namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def new_api_memory_search(query: str, namespace: str = "new_api", k: int = 3) -> list:
    """Search OKTIMAS memory for new-api notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def new_api_get_info() -> dict:
    """Return new-api integration info for discovery/registry."""
    return {
        "name": "new-api",
        "repo": "https://github.com/QuantumNous/new-api",
        "license": "unverified",
        "kind": "adapter",
        "available": _NEW_API_AVAILABLE,
        "load_error": _NEW_API_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_new_api_available",
            "new_api_memory_add",
            "new_api_memory_search",
        ],
    }


__all__ = [
    "is_new_api_available",
    "new_api_memory_add",
    "new_api_memory_search",
    "new_api_get_info",
]

if _NEW_API_AVAILABLE:
    _logger.info("new-api adapter configured")
else:
    _logger.debug("new-api adapter not configured")
