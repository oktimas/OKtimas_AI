"""evolver integration for OKTIMAS.

evolver (license GPL-3.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/evomap/evolver

License: GPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EVOMAP_EVOLVER_URL',)
_EVOMAP_EVOLVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EVOMAP_EVOLVER_ENDPOINT = _val
        break
_EVOMAP_EVOLVER_AVAILABLE = bool(_EVOMAP_EVOLVER_ENDPOINT)
_EVOMAP_EVOLVER_IMPORT_ERROR = None if _EVOMAP_EVOLVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the evolver adapter"
)


_logger = logging.getLogger("oktimas.evomap_evolver")


def is_evomap_evolver_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EVOMAP_EVOLVER_AVAILABLE


def evomap_evolver_memory_add(text: str, namespace: str = "evomap_evolver") -> str:
    """Store a note in the OKTIMAS memory layer under the evolver namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def evomap_evolver_memory_search(query: str, namespace: str = "evomap_evolver", k: int = 3) -> list:
    """Search OKTIMAS memory for evolver notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def evomap_evolver_get_info() -> dict:
    """Return evolver integration info for discovery/registry."""
    return {
        "name": "evolver",
        "repo": "https://github.com/evomap/evolver",
        "license": "GPL-3.0",
        "kind": "adapter",
        "available": _EVOMAP_EVOLVER_AVAILABLE,
        "load_error": _EVOMAP_EVOLVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_evomap_evolver_available",
            "evomap_evolver_memory_add",
            "evomap_evolver_memory_search",
        ],
    }


__all__ = [
    "is_evomap_evolver_available",
    "evomap_evolver_memory_add",
    "evomap_evolver_memory_search",
    "evomap_evolver_get_info",
]

if _EVOMAP_EVOLVER_AVAILABLE:
    _logger.info("evolver adapter configured")
else:
    _logger.debug("evolver adapter not configured")
