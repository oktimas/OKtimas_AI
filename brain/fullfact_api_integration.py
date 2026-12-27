"""FullFact/api integration for OKTIMAS.

FullFact/api (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/FullFact/api

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FULLFACT_API_URL',)
_FULLFACT_API_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FULLFACT_API_ENDPOINT = _val
        break
_FULLFACT_API_AVAILABLE = bool(_FULLFACT_API_ENDPOINT)
_FULLFACT_API_IMPORT_ERROR = None if _FULLFACT_API_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the FullFact/api adapter"
)


_logger = logging.getLogger("oktimas.fullfact_api")


def is_fullfact_api_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FULLFACT_API_AVAILABLE


def fullfact_api_memory_add(text: str, namespace: str = "fullfact_api") -> str:
    """Store a note in the OKTIMAS memory layer under the FullFact/api namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fullfact_api_memory_search(query: str, namespace: str = "fullfact_api", k: int = 3) -> list:
    """Search OKTIMAS memory for FullFact/api notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fullfact_api_get_info() -> dict:
    """Return FullFact/api integration info for discovery/registry."""
    return {
        "name": "FullFact/api",
        "repo": "https://github.com/FullFact/api",
        "license": "unverified",
        "kind": "adapter",
        "available": _FULLFACT_API_AVAILABLE,
        "load_error": _FULLFACT_API_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fullfact_api_available",
            "fullfact_api_memory_add",
            "fullfact_api_memory_search",
        ],
    }


__all__ = [
    "is_fullfact_api_available",
    "fullfact_api_memory_add",
    "fullfact_api_memory_search",
    "fullfact_api_get_info",
]

if _FULLFACT_API_AVAILABLE:
    _logger.info("FullFact/api adapter configured")
else:
    _logger.debug("FullFact/api adapter not configured")
