"""voltagent integration for OKTIMAS.

voltagent (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/voltagent/voltagent

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VOLTAGENT_VOLTAGENT_URL',)
_VOLTAGENT_VOLTAGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VOLTAGENT_VOLTAGENT_ENDPOINT = _val
        break
_VOLTAGENT_VOLTAGENT_AVAILABLE = bool(_VOLTAGENT_VOLTAGENT_ENDPOINT)
_VOLTAGENT_VOLTAGENT_IMPORT_ERROR = None if _VOLTAGENT_VOLTAGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the voltagent adapter"
)


_logger = logging.getLogger("oktimas.voltagent_voltagent")


def is_voltagent_voltagent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VOLTAGENT_VOLTAGENT_AVAILABLE


def voltagent_voltagent_memory_add(text: str, namespace: str = "voltagent_voltagent") -> str:
    """Store a note in the OKTIMAS memory layer under the voltagent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def voltagent_voltagent_memory_search(query: str, namespace: str = "voltagent_voltagent", k: int = 3) -> list:
    """Search OKTIMAS memory for voltagent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def voltagent_voltagent_get_info() -> dict:
    """Return voltagent integration info for discovery/registry."""
    return {
        "name": "voltagent",
        "repo": "https://github.com/voltagent/voltagent",
        "license": "MIT",
        "kind": "adapter",
        "available": _VOLTAGENT_VOLTAGENT_AVAILABLE,
        "load_error": _VOLTAGENT_VOLTAGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_voltagent_voltagent_available",
            "voltagent_voltagent_memory_add",
            "voltagent_voltagent_memory_search",
        ],
    }


__all__ = [
    "is_voltagent_voltagent_available",
    "voltagent_voltagent_memory_add",
    "voltagent_voltagent_memory_search",
    "voltagent_voltagent_get_info",
]

if _VOLTAGENT_VOLTAGENT_AVAILABLE:
    _logger.info("voltagent adapter configured")
else:
    _logger.debug("voltagent adapter not configured")
