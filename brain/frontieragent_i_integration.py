"""FrontierAgent integration for OKTIMAS.

FrontierAgent (Apache-2.0) [17] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ApodexAI/FrontierAgent

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FRONTIERAGENT_I_URL',)
_FRONTIERAGENT_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FRONTIERAGENT_I_ENDPOINT = _val
        break
_FRONTIERAGENT_I_AVAILABLE = bool(_FRONTIERAGENT_I_ENDPOINT)
_FRONTIERAGENT_I_IMPORT_ERROR = None if _FRONTIERAGENT_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the FrontierAgent adapter"
)


_logger = logging.getLogger("oktimas.frontieragent_i")


def is_frontieragent_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FRONTIERAGENT_I_AVAILABLE


def frontieragent_i_memory_add(text: str, namespace: str = "frontieragent_i") -> str:
    """Store a note in the OKTIMAS memory layer under the FrontierAgent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def frontieragent_i_memory_search(query: str, namespace: str = "frontieragent_i", k: int = 3) -> list:
    """Search OKTIMAS memory for FrontierAgent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def frontieragent_i_get_info() -> dict:
    """Return FrontierAgent integration info for discovery/registry."""
    return {
        "name": "FrontierAgent",
        "repo": "https://github.com/ApodexAI/FrontierAgent",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _FRONTIERAGENT_I_AVAILABLE,
        "load_error": _FRONTIERAGENT_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_frontieragent_i_available",
            "frontieragent_i_memory_add",
            "frontieragent_i_memory_search",
        ],
    }


__all__ = [
    "is_frontieragent_i_available",
    "frontieragent_i_memory_add",
    "frontieragent_i_memory_search",
    "frontieragent_i_get_info",
]

if _FRONTIERAGENT_I_AVAILABLE:
    _logger.info("FrontierAgent adapter configured")
else:
    _logger.debug("FrontierAgent adapter not configured")
