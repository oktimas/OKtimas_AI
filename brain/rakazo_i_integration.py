"""rakazo integration for OKTIMAS.

rakazo (Apache-2.0) [73] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/elie222/rakazo

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RAKAZO_I_URL',)
_RAKAZO_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RAKAZO_I_ENDPOINT = _val
        break
_RAKAZO_I_AVAILABLE = bool(_RAKAZO_I_ENDPOINT)
_RAKAZO_I_IMPORT_ERROR = None if _RAKAZO_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the rakazo adapter"
)


_logger = logging.getLogger("oktimas.rakazo_i")


def is_rakazo_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RAKAZO_I_AVAILABLE


def rakazo_i_memory_add(text: str, namespace: str = "rakazo_i") -> str:
    """Store a note in the OKTIMAS memory layer under the rakazo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rakazo_i_memory_search(query: str, namespace: str = "rakazo_i", k: int = 3) -> list:
    """Search OKTIMAS memory for rakazo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rakazo_i_get_info() -> dict:
    """Return rakazo integration info for discovery/registry."""
    return {
        "name": "rakazo",
        "repo": "https://github.com/elie222/rakazo",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _RAKAZO_I_AVAILABLE,
        "load_error": _RAKAZO_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rakazo_i_available",
            "rakazo_i_memory_add",
            "rakazo_i_memory_search",
        ],
    }


__all__ = [
    "is_rakazo_i_available",
    "rakazo_i_memory_add",
    "rakazo_i_memory_search",
    "rakazo_i_get_info",
]

if _RAKAZO_I_AVAILABLE:
    _logger.info("rakazo adapter configured")
else:
    _logger.debug("rakazo adapter not configured")
