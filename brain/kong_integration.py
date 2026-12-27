"""Kong integration for OKTIMAS.

Kong (unverified) [389] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Kong/kong

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_KONG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KONG_ENDPOINT = _val
        break
_KONG_AVAILABLE = bool(_KONG_ENDPOINT)
_KONG_IMPORT_ERROR = None if _KONG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Kong adapter"
)


_logger = logging.getLogger("oktimas.kong")


def is_kong_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KONG_AVAILABLE


def kong_memory_add(text: str, namespace: str = "kong") -> str:
    """Store a note in the OKTIMAS memory layer under the Kong namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kong_memory_search(query: str, namespace: str = "kong", k: int = 3) -> list:
    """Search OKTIMAS memory for Kong notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kong_get_info() -> dict:
    """Return Kong integration info for discovery/registry."""
    return {
        "name": "Kong",
        "repo": "https://github.com/Kong/kong",
        "license": "unverified",
        "kind": "adapter",
        "available": _KONG_AVAILABLE,
        "load_error": _KONG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kong_available",
            "kong_memory_add",
            "kong_memory_search",
        ],
    }


__all__ = [
    "is_kong_available",
    "kong_memory_add",
    "kong_memory_search",
    "kong_get_info",
]

if _KONG_AVAILABLE:
    _logger.info("Kong adapter configured")
else:
    _logger.debug("Kong adapter not configured")
