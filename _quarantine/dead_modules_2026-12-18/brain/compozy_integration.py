"""compozy integration for OKTIMAS.

compozy (MIT) [20] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/compozy/compozy

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COMPOZY_URL',)
_COMPOZY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COMPOZY_ENDPOINT = _val
        break
_COMPOZY_AVAILABLE = bool(_COMPOZY_ENDPOINT)
_COMPOZY_IMPORT_ERROR = None if _COMPOZY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the compozy adapter"
)


_logger = logging.getLogger("oktimas.compozy")


def is_compozy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COMPOZY_AVAILABLE


def compozy_memory_add(text: str, namespace: str = "compozy") -> str:
    """Store a note in the OKTIMAS memory layer under the compozy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def compozy_memory_search(query: str, namespace: str = "compozy", k: int = 3) -> list:
    """Search OKTIMAS memory for compozy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def compozy_get_info() -> dict:
    """Return compozy integration info for discovery/registry."""
    return {
        "name": "compozy",
        "repo": "https://github.com/compozy/compozy",
        "license": "MIT",
        "kind": "adapter",
        "available": _COMPOZY_AVAILABLE,
        "load_error": _COMPOZY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_compozy_available",
            "compozy_memory_add",
            "compozy_memory_search",
        ],
    }


__all__ = [
    "is_compozy_available",
    "compozy_memory_add",
    "compozy_memory_search",
    "compozy_get_info",
]

if _COMPOZY_AVAILABLE:
    _logger.info("compozy adapter configured")
else:
    _logger.debug("compozy adapter not configured")
