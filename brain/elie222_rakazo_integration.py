"""rakazo integration for OKTIMAS.

rakazo (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/elie222/rakazo

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ELIE222_RAKAZO_URL',)
_ELIE222_RAKAZO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ELIE222_RAKAZO_ENDPOINT = _val
        break
_ELIE222_RAKAZO_AVAILABLE = bool(_ELIE222_RAKAZO_ENDPOINT)
_ELIE222_RAKAZO_IMPORT_ERROR = None if _ELIE222_RAKAZO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the rakazo adapter"
)


_logger = logging.getLogger("oktimas.elie222_rakazo")


def is_elie222_rakazo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ELIE222_RAKAZO_AVAILABLE


def elie222_rakazo_memory_add(text: str, namespace: str = "elie222_rakazo") -> str:
    """Store a note in the OKTIMAS memory layer under the rakazo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def elie222_rakazo_memory_search(query: str, namespace: str = "elie222_rakazo", k: int = 3) -> list:
    """Search OKTIMAS memory for rakazo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def elie222_rakazo_get_info() -> dict:
    """Return rakazo integration info for discovery/registry."""
    return {
        "name": "rakazo",
        "repo": "https://github.com/elie222/rakazo",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _ELIE222_RAKAZO_AVAILABLE,
        "load_error": _ELIE222_RAKAZO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_elie222_rakazo_available",
            "elie222_rakazo_memory_add",
            "elie222_rakazo_memory_search",
        ],
    }


__all__ = [
    "is_elie222_rakazo_available",
    "elie222_rakazo_memory_add",
    "elie222_rakazo_memory_search",
    "elie222_rakazo_get_info",
]

if _ELIE222_RAKAZO_AVAILABLE:
    _logger.info("rakazo adapter configured")
else:
    _logger.debug("rakazo adapter not configured")
