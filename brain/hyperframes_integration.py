"""hyperframes integration for OKTIMAS.

hyperframes (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/heygen-com/hyperframes

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HYPERFRAMES_URL',)
_HYPERFRAMES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HYPERFRAMES_ENDPOINT = _val
        break
_HYPERFRAMES_AVAILABLE = bool(_HYPERFRAMES_ENDPOINT)
_HYPERFRAMES_IMPORT_ERROR = None if _HYPERFRAMES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the hyperframes adapter"
)


_logger = logging.getLogger("oktimas.hyperframes")


def is_hyperframes_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HYPERFRAMES_AVAILABLE


def hyperframes_memory_add(text: str, namespace: str = "hyperframes") -> str:
    """Store a note in the OKTIMAS memory layer under the hyperframes namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hyperframes_memory_search(query: str, namespace: str = "hyperframes", k: int = 3) -> list:
    """Search OKTIMAS memory for hyperframes notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hyperframes_get_info() -> dict:
    """Return hyperframes integration info for discovery/registry."""
    return {
        "name": "hyperframes",
        "repo": "https://github.com/heygen-com/hyperframes",
        "license": "unverified",
        "kind": "adapter",
        "available": _HYPERFRAMES_AVAILABLE,
        "load_error": _HYPERFRAMES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hyperframes_available",
            "hyperframes_memory_add",
            "hyperframes_memory_search",
        ],
    }


__all__ = [
    "is_hyperframes_available",
    "hyperframes_memory_add",
    "hyperframes_memory_search",
    "hyperframes_get_info",
]

if _HYPERFRAMES_AVAILABLE:
    _logger.info("hyperframes adapter configured")
else:
    _logger.debug("hyperframes adapter not configured")
