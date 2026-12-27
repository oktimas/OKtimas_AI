"""EVerest integration for OKTIMAS.

EVerest (Apache-2.0) [311] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/EVerest/everest-core

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EVEREST_DIR',)
_EVEREST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EVEREST_ENDPOINT = _val
        break
_EVEREST_AVAILABLE = bool(_EVEREST_ENDPOINT)
_EVEREST_IMPORT_ERROR = None if _EVEREST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the EVerest adapter"
)


_logger = logging.getLogger("oktimas.everest")


def is_everest_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EVEREST_AVAILABLE


def everest_memory_add(text: str, namespace: str = "everest") -> str:
    """Store a note in the OKTIMAS memory layer under the EVerest namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def everest_memory_search(query: str, namespace: str = "everest", k: int = 3) -> list:
    """Search OKTIMAS memory for EVerest notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def everest_get_info() -> dict:
    """Return EVerest integration info for discovery/registry."""
    return {
        "name": "EVerest",
        "repo": "https://github.com/EVerest/everest-core",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _EVEREST_AVAILABLE,
        "load_error": _EVEREST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_everest_available",
            "everest_memory_add",
            "everest_memory_search",
        ],
    }


__all__ = [
    "is_everest_available",
    "everest_memory_add",
    "everest_memory_search",
    "everest_get_info",
]

if _EVEREST_AVAILABLE:
    _logger.info("EVerest adapter configured")
else:
    _logger.debug("EVerest adapter not configured")
