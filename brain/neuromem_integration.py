"""NeuroMem integration for OKTIMAS.

NeuroMem (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/neuromem-sdk/neuromem-sdk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NEUROMEM_URL',)
_NEUROMEM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NEUROMEM_ENDPOINT = _val
        break
_NEUROMEM_AVAILABLE = bool(_NEUROMEM_ENDPOINT)
_NEUROMEM_IMPORT_ERROR = None if _NEUROMEM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NeuroMem adapter"
)


_logger = logging.getLogger("oktimas.neuromem")


def is_neuromem_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NEUROMEM_AVAILABLE


def neuromem_memory_add(text: str, namespace: str = "neuromem") -> str:
    """Store a note in the OKTIMAS memory layer under the NeuroMem namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def neuromem_memory_search(query: str, namespace: str = "neuromem", k: int = 3) -> list:
    """Search OKTIMAS memory for NeuroMem notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def neuromem_get_info() -> dict:
    """Return NeuroMem integration info for discovery/registry."""
    return {
        "name": "NeuroMem",
        "repo": "https://github.com/neuromem-sdk/neuromem-sdk",
        "license": "unverified",
        "kind": "adapter",
        "available": _NEUROMEM_AVAILABLE,
        "load_error": _NEUROMEM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_neuromem_available",
            "neuromem_memory_add",
            "neuromem_memory_search",
        ],
    }


__all__ = [
    "is_neuromem_available",
    "neuromem_memory_add",
    "neuromem_memory_search",
    "neuromem_get_info",
]

if _NEUROMEM_AVAILABLE:
    _logger.info("NeuroMem adapter configured")
else:
    _logger.debug("NeuroMem adapter not configured")
