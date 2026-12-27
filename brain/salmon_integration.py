"""Salmon integration for OKTIMAS.

Salmon (unverified) [1015] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/COMBINE-lab/salmon

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SALMON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SALMON_ENDPOINT = _val
        break
_SALMON_AVAILABLE = bool(_SALMON_ENDPOINT)
_SALMON_IMPORT_ERROR = None if _SALMON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Salmon adapter"
)


_logger = logging.getLogger("oktimas.salmon")


def is_salmon_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SALMON_AVAILABLE


def salmon_memory_add(text: str, namespace: str = "salmon") -> str:
    """Store a note in the OKTIMAS memory layer under the Salmon namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def salmon_memory_search(query: str, namespace: str = "salmon", k: int = 3) -> list:
    """Search OKTIMAS memory for Salmon notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def salmon_get_info() -> dict:
    """Return Salmon integration info for discovery/registry."""
    return {
        "name": "Salmon",
        "repo": "https://github.com/COMBINE-lab/salmon",
        "license": "unverified",
        "kind": "adapter",
        "available": _SALMON_AVAILABLE,
        "load_error": _SALMON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_salmon_available",
            "salmon_memory_add",
            "salmon_memory_search",
        ],
    }


__all__ = [
    "is_salmon_available",
    "salmon_memory_add",
    "salmon_memory_search",
    "salmon_get_info",
]

if _SALMON_AVAILABLE:
    _logger.info("Salmon adapter configured")
else:
    _logger.debug("Salmon adapter not configured")
