"""Leon integration for OKTIMAS.

Leon (unverified) [722] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/leon-ai/leon

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_LEON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LEON_ENDPOINT = _val
        break
_LEON_AVAILABLE = bool(_LEON_ENDPOINT)
_LEON_IMPORT_ERROR = None if _LEON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Leon adapter"
)


_logger = logging.getLogger("oktimas.leon")


def is_leon_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LEON_AVAILABLE


def leon_memory_add(text: str, namespace: str = "leon") -> str:
    """Store a note in the OKTIMAS memory layer under the Leon namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def leon_memory_search(query: str, namespace: str = "leon", k: int = 3) -> list:
    """Search OKTIMAS memory for Leon notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def leon_get_info() -> dict:
    """Return Leon integration info for discovery/registry."""
    return {
        "name": "Leon",
        "repo": "https://github.com/leon-ai/leon",
        "license": "unverified",
        "kind": "adapter",
        "available": _LEON_AVAILABLE,
        "load_error": _LEON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_leon_available",
            "leon_memory_add",
            "leon_memory_search",
        ],
    }


__all__ = [
    "is_leon_available",
    "leon_memory_add",
    "leon_memory_search",
    "leon_get_info",
]

if _LEON_AVAILABLE:
    _logger.info("Leon adapter configured")
else:
    _logger.debug("Leon adapter not configured")
