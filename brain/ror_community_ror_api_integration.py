"""ror-community/ror-api integration for OKTIMAS.

ror-community/ror-api (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ror-community/ror-api

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ROR_COMMUNITY_ROR_API_URL',)
_ROR_COMMUNITY_ROR_API_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ROR_COMMUNITY_ROR_API_ENDPOINT = _val
        break
_ROR_COMMUNITY_ROR_API_AVAILABLE = bool(_ROR_COMMUNITY_ROR_API_ENDPOINT)
_ROR_COMMUNITY_ROR_API_IMPORT_ERROR = None if _ROR_COMMUNITY_ROR_API_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ror-community/ror-api adapter"
)


_logger = logging.getLogger("oktimas.ror_community_ror_api")


def is_ror_community_ror_api_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ROR_COMMUNITY_ROR_API_AVAILABLE


def ror_community_ror_api_memory_add(text: str, namespace: str = "ror_community_ror_api") -> str:
    """Store a note in the OKTIMAS memory layer under the ror-community/ror-api namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ror_community_ror_api_memory_search(query: str, namespace: str = "ror_community_ror_api", k: int = 3) -> list:
    """Search OKTIMAS memory for ror-community/ror-api notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ror_community_ror_api_get_info() -> dict:
    """Return ror-community/ror-api integration info for discovery/registry."""
    return {
        "name": "ror-community/ror-api",
        "repo": "https://github.com/ror-community/ror-api",
        "license": "unverified",
        "kind": "adapter",
        "available": _ROR_COMMUNITY_ROR_API_AVAILABLE,
        "load_error": _ROR_COMMUNITY_ROR_API_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ror_community_ror_api_available",
            "ror_community_ror_api_memory_add",
            "ror_community_ror_api_memory_search",
        ],
    }


__all__ = [
    "is_ror_community_ror_api_available",
    "ror_community_ror_api_memory_add",
    "ror_community_ror_api_memory_search",
    "ror_community_ror_api_get_info",
]

if _ROR_COMMUNITY_ROR_API_AVAILABLE:
    _logger.info("ror-community/ror-api adapter configured")
else:
    _logger.debug("ror-community/ror-api adapter not configured")
