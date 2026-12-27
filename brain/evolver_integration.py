"""evolver integration for OKTIMAS.

evolver (GPL-3.0) [48] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/EvoMap/evolver

License: GPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EVOLVER_URL',)
_EVOLVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EVOLVER_ENDPOINT = _val
        break
_EVOLVER_AVAILABLE = bool(_EVOLVER_ENDPOINT)
_EVOLVER_IMPORT_ERROR = None if _EVOLVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the evolver adapter"
)


_logger = logging.getLogger("oktimas.evolver")


def is_evolver_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EVOLVER_AVAILABLE


def evolver_memory_add(text: str, namespace: str = "evolver") -> str:
    """Store a note in the OKTIMAS memory layer under the evolver namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def evolver_memory_search(query: str, namespace: str = "evolver", k: int = 3) -> list:
    """Search OKTIMAS memory for evolver notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def evolver_get_info() -> dict:
    """Return evolver integration info for discovery/registry."""
    return {
        "name": "evolver",
        "repo": "https://github.com/EvoMap/evolver",
        "license": "GPL-3.0",
        "kind": "adapter",
        "available": _EVOLVER_AVAILABLE,
        "load_error": _EVOLVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_evolver_available",
            "evolver_memory_add",
            "evolver_memory_search",
        ],
    }


__all__ = [
    "is_evolver_available",
    "evolver_memory_add",
    "evolver_memory_search",
    "evolver_get_info",
]

if _EVOLVER_AVAILABLE:
    _logger.info("evolver adapter configured")
else:
    _logger.debug("evolver adapter not configured")
