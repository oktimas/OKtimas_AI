"""apollo integration for OKTIMAS.

apollo (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ApolloAuto/apollo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('APOLLO_URL',)
_APOLLO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _APOLLO_ENDPOINT = _val
        break
_APOLLO_AVAILABLE = bool(_APOLLO_ENDPOINT)
_APOLLO_IMPORT_ERROR = None if _APOLLO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the apollo adapter"
)


_logger = logging.getLogger("oktimas.apollo")


def is_apollo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _APOLLO_AVAILABLE


def apollo_memory_add(text: str, namespace: str = "apollo") -> str:
    """Store a note in the OKTIMAS memory layer under the apollo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def apollo_memory_search(query: str, namespace: str = "apollo", k: int = 3) -> list:
    """Search OKTIMAS memory for apollo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def apollo_get_info() -> dict:
    """Return apollo integration info for discovery/registry."""
    return {
        "name": "apollo",
        "repo": "https://github.com/ApolloAuto/apollo",
        "license": "unverified",
        "kind": "adapter",
        "available": _APOLLO_AVAILABLE,
        "load_error": _APOLLO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_apollo_available",
            "apollo_memory_add",
            "apollo_memory_search",
        ],
    }


__all__ = [
    "is_apollo_available",
    "apollo_memory_add",
    "apollo_memory_search",
    "apollo_get_info",
]

if _APOLLO_AVAILABLE:
    _logger.info("apollo adapter configured")
else:
    _logger.debug("apollo adapter not configured")
