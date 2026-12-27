"""One API integration for OKTIMAS.

One API (MIT) [B28] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/songquanpeng/one-api

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ONEAPI_BASE_URL',)
_ONE_API_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ONE_API_ENDPOINT = _val
        break
_ONE_API_AVAILABLE = bool(_ONE_API_ENDPOINT)
_ONE_API_IMPORT_ERROR = None if _ONE_API_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the One API adapter"
)


_logger = logging.getLogger("oktimas.one_api")


def is_one_api_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ONE_API_AVAILABLE


def one_api_memory_add(text: str, namespace: str = "one_api") -> str:
    """Store a note in the OKTIMAS memory layer under the One API namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def one_api_memory_search(query: str, namespace: str = "one_api", k: int = 3) -> list:
    """Search OKTIMAS memory for One API notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def one_api_get_info() -> dict:
    """Return One API integration info for discovery/registry."""
    return {
        "name": "One API",
        "repo": "https://github.com/songquanpeng/one-api",
        "license": "MIT",
        "kind": "adapter",
        "available": _ONE_API_AVAILABLE,
        "load_error": _ONE_API_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_one_api_available",
            "one_api_memory_add",
            "one_api_memory_search",
        ],
    }


__all__ = [
    "is_one_api_available",
    "one_api_memory_add",
    "one_api_memory_search",
    "one_api_get_info",
]

if _ONE_API_AVAILABLE:
    _logger.info("One API adapter configured")
else:
    _logger.debug("One API adapter not configured")
