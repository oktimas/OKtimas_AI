"""dynolab integration for OKTIMAS.

dynolab (MIT) [58] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/canivel/dynolab

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DYNOLAB_URL',)
_DYNOLAB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DYNOLAB_ENDPOINT = _val
        break
_DYNOLAB_AVAILABLE = bool(_DYNOLAB_ENDPOINT)
_DYNOLAB_IMPORT_ERROR = None if _DYNOLAB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dynolab adapter"
)


_logger = logging.getLogger("oktimas.dynolab")


def is_dynolab_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DYNOLAB_AVAILABLE


def dynolab_memory_add(text: str, namespace: str = "dynolab") -> str:
    """Store a note in the OKTIMAS memory layer under the dynolab namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dynolab_memory_search(query: str, namespace: str = "dynolab", k: int = 3) -> list:
    """Search OKTIMAS memory for dynolab notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dynolab_get_info() -> dict:
    """Return dynolab integration info for discovery/registry."""
    return {
        "name": "dynolab",
        "repo": "https://github.com/canivel/dynolab",
        "license": "MIT",
        "kind": "adapter",
        "available": _DYNOLAB_AVAILABLE,
        "load_error": _DYNOLAB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dynolab_available",
            "dynolab_memory_add",
            "dynolab_memory_search",
        ],
    }


__all__ = [
    "is_dynolab_available",
    "dynolab_memory_add",
    "dynolab_memory_search",
    "dynolab_get_info",
]

if _DYNOLAB_AVAILABLE:
    _logger.info("dynolab adapter configured")
else:
    _logger.debug("dynolab adapter not configured")
