"""ragent integration for OKTIMAS.

ragent (Apache-2.0) [84] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nageoffer/ragent

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RAGENT_URL',)
_RAGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RAGENT_ENDPOINT = _val
        break
_RAGENT_AVAILABLE = bool(_RAGENT_ENDPOINT)
_RAGENT_IMPORT_ERROR = None if _RAGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ragent adapter"
)


_logger = logging.getLogger("oktimas.ragent")


def is_ragent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RAGENT_AVAILABLE


def ragent_memory_add(text: str, namespace: str = "ragent") -> str:
    """Store a note in the OKTIMAS memory layer under the ragent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ragent_memory_search(query: str, namespace: str = "ragent", k: int = 3) -> list:
    """Search OKTIMAS memory for ragent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ragent_get_info() -> dict:
    """Return ragent integration info for discovery/registry."""
    return {
        "name": "ragent",
        "repo": "https://github.com/nageoffer/ragent",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _RAGENT_AVAILABLE,
        "load_error": _RAGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ragent_available",
            "ragent_memory_add",
            "ragent_memory_search",
        ],
    }


__all__ = [
    "is_ragent_available",
    "ragent_memory_add",
    "ragent_memory_search",
    "ragent_get_info",
]

if _RAGENT_AVAILABLE:
    _logger.info("ragent adapter configured")
else:
    _logger.debug("ragent adapter not configured")
