"""searxng/searxng integration for OKTIMAS.

searxng/searxng (unverified) [1224] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/searxng/searxng

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SEARXNG_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SEARXNG_2_ENDPOINT = _val
        break
_SEARXNG_2_AVAILABLE = bool(_SEARXNG_2_ENDPOINT)
_SEARXNG_2_IMPORT_ERROR = None if _SEARXNG_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the searxng/searxng adapter"
)


_logger = logging.getLogger("oktimas.searxng_2")


def is_searxng_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SEARXNG_2_AVAILABLE


def searxng_2_memory_add(text: str, namespace: str = "searxng_2") -> str:
    """Store a note in the OKTIMAS memory layer under the searxng/searxng namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def searxng_2_memory_search(query: str, namespace: str = "searxng_2", k: int = 3) -> list:
    """Search OKTIMAS memory for searxng/searxng notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def searxng_2_get_info() -> dict:
    """Return searxng/searxng integration info for discovery/registry."""
    return {
        "name": "searxng/searxng",
        "repo": "https://github.com/searxng/searxng",
        "license": "unverified",
        "kind": "adapter",
        "available": _SEARXNG_2_AVAILABLE,
        "load_error": _SEARXNG_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_searxng_2_available",
            "searxng_2_memory_add",
            "searxng_2_memory_search",
        ],
    }


__all__ = [
    "is_searxng_2_available",
    "searxng_2_memory_add",
    "searxng_2_memory_search",
    "searxng_2_get_info",
]

if _SEARXNG_2_AVAILABLE:
    _logger.info("searxng/searxng adapter configured")
else:
    _logger.debug("searxng/searxng adapter not configured")
