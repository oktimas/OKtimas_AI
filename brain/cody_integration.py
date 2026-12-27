"""cody integration for OKTIMAS.

cody (MIT) [6] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ajhous44/cody

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CODY_URL',)
_CODY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CODY_ENDPOINT = _val
        break
_CODY_AVAILABLE = bool(_CODY_ENDPOINT)
_CODY_IMPORT_ERROR = None if _CODY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cody adapter"
)


_logger = logging.getLogger("oktimas.cody")


def is_cody_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CODY_AVAILABLE


def cody_memory_add(text: str, namespace: str = "cody") -> str:
    """Store a note in the OKTIMAS memory layer under the cody namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cody_memory_search(query: str, namespace: str = "cody", k: int = 3) -> list:
    """Search OKTIMAS memory for cody notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cody_get_info() -> dict:
    """Return cody integration info for discovery/registry."""
    return {
        "name": "cody",
        "repo": "https://github.com/ajhous44/cody",
        "license": "MIT",
        "kind": "adapter",
        "available": _CODY_AVAILABLE,
        "load_error": _CODY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cody_available",
            "cody_memory_add",
            "cody_memory_search",
        ],
    }


__all__ = [
    "is_cody_available",
    "cody_memory_add",
    "cody_memory_search",
    "cody_get_info",
]

if _CODY_AVAILABLE:
    _logger.info("cody adapter configured")
else:
    _logger.debug("cody adapter not configured")
