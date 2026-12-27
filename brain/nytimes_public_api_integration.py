"""nytimes/public-api integration for OKTIMAS.

nytimes/public-api (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nytimes/public-api

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NYTIMES_PUBLIC_API_URL',)
_NYTIMES_PUBLIC_API_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NYTIMES_PUBLIC_API_ENDPOINT = _val
        break
_NYTIMES_PUBLIC_API_AVAILABLE = bool(_NYTIMES_PUBLIC_API_ENDPOINT)
_NYTIMES_PUBLIC_API_IMPORT_ERROR = None if _NYTIMES_PUBLIC_API_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nytimes/public-api adapter"
)


_logger = logging.getLogger("oktimas.nytimes_public_api")


def is_nytimes_public_api_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NYTIMES_PUBLIC_API_AVAILABLE


def nytimes_public_api_memory_add(text: str, namespace: str = "nytimes_public_api") -> str:
    """Store a note in the OKTIMAS memory layer under the nytimes/public-api namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nytimes_public_api_memory_search(query: str, namespace: str = "nytimes_public_api", k: int = 3) -> list:
    """Search OKTIMAS memory for nytimes/public-api notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nytimes_public_api_get_info() -> dict:
    """Return nytimes/public-api integration info for discovery/registry."""
    return {
        "name": "nytimes/public-api",
        "repo": "https://github.com/nytimes/public-api",
        "license": "unverified",
        "kind": "adapter",
        "available": _NYTIMES_PUBLIC_API_AVAILABLE,
        "load_error": _NYTIMES_PUBLIC_API_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nytimes_public_api_available",
            "nytimes_public_api_memory_add",
            "nytimes_public_api_memory_search",
        ],
    }


__all__ = [
    "is_nytimes_public_api_available",
    "nytimes_public_api_memory_add",
    "nytimes_public_api_memory_search",
    "nytimes_public_api_get_info",
]

if _NYTIMES_PUBLIC_API_AVAILABLE:
    _logger.info("nytimes/public-api adapter configured")
else:
    _logger.debug("nytimes/public-api adapter not configured")
