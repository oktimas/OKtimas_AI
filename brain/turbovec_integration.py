"""turbovec integration for OKTIMAS.

turbovec (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/RyanCodrai/turbovec

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TURBOVEC_URL',)
_TURBOVEC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TURBOVEC_ENDPOINT = _val
        break
_TURBOVEC_AVAILABLE = bool(_TURBOVEC_ENDPOINT)
_TURBOVEC_IMPORT_ERROR = None if _TURBOVEC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the turbovec adapter"
)


_logger = logging.getLogger("oktimas.turbovec")


def is_turbovec_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TURBOVEC_AVAILABLE


def turbovec_memory_add(text: str, namespace: str = "turbovec") -> str:
    """Store a note in the OKTIMAS memory layer under the turbovec namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def turbovec_memory_search(query: str, namespace: str = "turbovec", k: int = 3) -> list:
    """Search OKTIMAS memory for turbovec notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def turbovec_get_info() -> dict:
    """Return turbovec integration info for discovery/registry."""
    return {
        "name": "turbovec",
        "repo": "https://github.com/RyanCodrai/turbovec",
        "license": "unverified",
        "kind": "adapter",
        "available": _TURBOVEC_AVAILABLE,
        "load_error": _TURBOVEC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_turbovec_available",
            "turbovec_memory_add",
            "turbovec_memory_search",
        ],
    }


__all__ = [
    "is_turbovec_available",
    "turbovec_memory_add",
    "turbovec_memory_search",
    "turbovec_get_info",
]

if _TURBOVEC_AVAILABLE:
    _logger.info("turbovec adapter configured")
else:
    _logger.debug("turbovec adapter not configured")
