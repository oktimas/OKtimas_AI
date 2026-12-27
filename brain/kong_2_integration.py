"""kong integration for OKTIMAS.

kong (unverified) [1505] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Kong/kong

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_KONG_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KONG_2_ENDPOINT = _val
        break
_KONG_2_AVAILABLE = bool(_KONG_2_ENDPOINT)
_KONG_2_IMPORT_ERROR = None if _KONG_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kong adapter"
)


_logger = logging.getLogger("oktimas.kong_2")


def is_kong_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KONG_2_AVAILABLE


def kong_2_memory_add(text: str, namespace: str = "kong_2") -> str:
    """Store a note in the OKTIMAS memory layer under the kong namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kong_2_memory_search(query: str, namespace: str = "kong_2", k: int = 3) -> list:
    """Search OKTIMAS memory for kong notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kong_2_get_info() -> dict:
    """Return kong integration info for discovery/registry."""
    return {
        "name": "kong",
        "repo": "https://github.com/Kong/kong",
        "license": "unverified",
        "kind": "adapter",
        "available": _KONG_2_AVAILABLE,
        "load_error": _KONG_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kong_2_available",
            "kong_2_memory_add",
            "kong_2_memory_search",
        ],
    }


__all__ = [
    "is_kong_2_available",
    "kong_2_memory_add",
    "kong_2_memory_search",
    "kong_2_get_info",
]

if _KONG_2_AVAILABLE:
    _logger.info("kong adapter configured")
else:
    _logger.debug("kong adapter not configured")
