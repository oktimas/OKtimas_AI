"""nebula integration for OKTIMAS.

nebula (Apache-2.0) [29] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vesoft-inc/nebula

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NEBULA_J_URL',)
_NEBULA_J_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NEBULA_J_ENDPOINT = _val
        break
_NEBULA_J_AVAILABLE = bool(_NEBULA_J_ENDPOINT)
_NEBULA_J_IMPORT_ERROR = None if _NEBULA_J_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nebula adapter"
)


_logger = logging.getLogger("oktimas.nebula_j")


def is_nebula_j_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NEBULA_J_AVAILABLE


def nebula_j_memory_add(text: str, namespace: str = "nebula_j") -> str:
    """Store a note in the OKTIMAS memory layer under the nebula namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nebula_j_memory_search(query: str, namespace: str = "nebula_j", k: int = 3) -> list:
    """Search OKTIMAS memory for nebula notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nebula_j_get_info() -> dict:
    """Return nebula integration info for discovery/registry."""
    return {
        "name": "nebula",
        "repo": "https://github.com/vesoft-inc/nebula",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _NEBULA_J_AVAILABLE,
        "load_error": _NEBULA_J_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nebula_j_available",
            "nebula_j_memory_add",
            "nebula_j_memory_search",
        ],
    }


__all__ = [
    "is_nebula_j_available",
    "nebula_j_memory_add",
    "nebula_j_memory_search",
    "nebula_j_get_info",
]

if _NEBULA_J_AVAILABLE:
    _logger.info("nebula adapter configured")
else:
    _logger.debug("nebula adapter not configured")
