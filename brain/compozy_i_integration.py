"""compozy integration for OKTIMAS.

compozy (MIT) [20] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/compozy/compozy

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COMPOZY_I_URL',)
_COMPOZY_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COMPOZY_I_ENDPOINT = _val
        break
_COMPOZY_I_AVAILABLE = bool(_COMPOZY_I_ENDPOINT)
_COMPOZY_I_IMPORT_ERROR = None if _COMPOZY_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the compozy adapter"
)


_logger = logging.getLogger("oktimas.compozy_i")


def is_compozy_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COMPOZY_I_AVAILABLE


def compozy_i_memory_add(text: str, namespace: str = "compozy_i") -> str:
    """Store a note in the OKTIMAS memory layer under the compozy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def compozy_i_memory_search(query: str, namespace: str = "compozy_i", k: int = 3) -> list:
    """Search OKTIMAS memory for compozy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def compozy_i_get_info() -> dict:
    """Return compozy integration info for discovery/registry."""
    return {
        "name": "compozy",
        "repo": "https://github.com/compozy/compozy",
        "license": "MIT",
        "kind": "adapter",
        "available": _COMPOZY_I_AVAILABLE,
        "load_error": _COMPOZY_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_compozy_i_available",
            "compozy_i_memory_add",
            "compozy_i_memory_search",
        ],
    }


__all__ = [
    "is_compozy_i_available",
    "compozy_i_memory_add",
    "compozy_i_memory_search",
    "compozy_i_get_info",
]

if _COMPOZY_I_AVAILABLE:
    _logger.info("compozy adapter configured")
else:
    _logger.debug("compozy adapter not configured")
