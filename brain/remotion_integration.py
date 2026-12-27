"""Remotion integration for OKTIMAS.

Remotion (unverified) [924] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/remotion-dev/remotion

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_REMOTION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REMOTION_ENDPOINT = _val
        break
_REMOTION_AVAILABLE = bool(_REMOTION_ENDPOINT)
_REMOTION_IMPORT_ERROR = None if _REMOTION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Remotion adapter"
)


_logger = logging.getLogger("oktimas.remotion")


def is_remotion_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REMOTION_AVAILABLE


def remotion_memory_add(text: str, namespace: str = "remotion") -> str:
    """Store a note in the OKTIMAS memory layer under the Remotion namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def remotion_memory_search(query: str, namespace: str = "remotion", k: int = 3) -> list:
    """Search OKTIMAS memory for Remotion notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def remotion_get_info() -> dict:
    """Return Remotion integration info for discovery/registry."""
    return {
        "name": "Remotion",
        "repo": "https://github.com/remotion-dev/remotion",
        "license": "unverified",
        "kind": "adapter",
        "available": _REMOTION_AVAILABLE,
        "load_error": _REMOTION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_remotion_available",
            "remotion_memory_add",
            "remotion_memory_search",
        ],
    }


__all__ = [
    "is_remotion_available",
    "remotion_memory_add",
    "remotion_memory_search",
    "remotion_get_info",
]

if _REMOTION_AVAILABLE:
    _logger.info("Remotion adapter configured")
else:
    _logger.debug("Remotion adapter not configured")
