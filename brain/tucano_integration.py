"""tucano integration for OKTIMAS.

tucano (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/eduwxyz/tucano

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TUCANO_URL',)
_TUCANO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TUCANO_ENDPOINT = _val
        break
_TUCANO_AVAILABLE = bool(_TUCANO_ENDPOINT)
_TUCANO_IMPORT_ERROR = None if _TUCANO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tucano adapter"
)


_logger = logging.getLogger("oktimas.tucano")


def is_tucano_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TUCANO_AVAILABLE


def tucano_memory_add(text: str, namespace: str = "tucano") -> str:
    """Store a note in the OKTIMAS memory layer under the tucano namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tucano_memory_search(query: str, namespace: str = "tucano", k: int = 3) -> list:
    """Search OKTIMAS memory for tucano notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tucano_get_info() -> dict:
    """Return tucano integration info for discovery/registry."""
    return {
        "name": "tucano",
        "repo": "https://github.com/eduwxyz/tucano",
        "license": "unverified",
        "kind": "adapter",
        "available": _TUCANO_AVAILABLE,
        "load_error": _TUCANO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tucano_available",
            "tucano_memory_add",
            "tucano_memory_search",
        ],
    }


__all__ = [
    "is_tucano_available",
    "tucano_memory_add",
    "tucano_memory_search",
    "tucano_get_info",
]

if _TUCANO_AVAILABLE:
    _logger.info("tucano adapter configured")
else:
    _logger.debug("tucano adapter not configured")
