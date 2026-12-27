"""maestro integration for OKTIMAS.

maestro (Apache-2.0) [112] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/roboflow/maestro

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MAESTRO_J_URL',)
_MAESTRO_J_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MAESTRO_J_ENDPOINT = _val
        break
_MAESTRO_J_AVAILABLE = bool(_MAESTRO_J_ENDPOINT)
_MAESTRO_J_IMPORT_ERROR = None if _MAESTRO_J_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the maestro adapter"
)


_logger = logging.getLogger("oktimas.maestro_j")


def is_maestro_j_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MAESTRO_J_AVAILABLE


def maestro_j_memory_add(text: str, namespace: str = "maestro_j") -> str:
    """Store a note in the OKTIMAS memory layer under the maestro namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def maestro_j_memory_search(query: str, namespace: str = "maestro_j", k: int = 3) -> list:
    """Search OKTIMAS memory for maestro notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def maestro_j_get_info() -> dict:
    """Return maestro integration info for discovery/registry."""
    return {
        "name": "maestro",
        "repo": "https://github.com/roboflow/maestro",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _MAESTRO_J_AVAILABLE,
        "load_error": _MAESTRO_J_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_maestro_j_available",
            "maestro_j_memory_add",
            "maestro_j_memory_search",
        ],
    }


__all__ = [
    "is_maestro_j_available",
    "maestro_j_memory_add",
    "maestro_j_memory_search",
    "maestro_j_get_info",
]

if _MAESTRO_J_AVAILABLE:
    _logger.info("maestro adapter configured")
else:
    _logger.debug("maestro adapter not configured")
