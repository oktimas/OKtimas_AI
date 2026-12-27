"""projectlibre/projectlibre integration for OKTIMAS.

projectlibre/projectlibre (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/projectlibre/projectlibre

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PROJECTLIBRE_PROJECTLIBRE_URL',)
_PROJECTLIBRE_PROJECTLIBRE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PROJECTLIBRE_PROJECTLIBRE_ENDPOINT = _val
        break
_PROJECTLIBRE_PROJECTLIBRE_AVAILABLE = bool(_PROJECTLIBRE_PROJECTLIBRE_ENDPOINT)
_PROJECTLIBRE_PROJECTLIBRE_IMPORT_ERROR = None if _PROJECTLIBRE_PROJECTLIBRE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the projectlibre/projectlibre adapter"
)


_logger = logging.getLogger("oktimas.projectlibre_projectlibre")


def is_projectlibre_projectlibre_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PROJECTLIBRE_PROJECTLIBRE_AVAILABLE


def projectlibre_projectlibre_memory_add(text: str, namespace: str = "projectlibre_projectlibre") -> str:
    """Store a note in the OKTIMAS memory layer under the projectlibre/projectlibre namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def projectlibre_projectlibre_memory_search(query: str, namespace: str = "projectlibre_projectlibre", k: int = 3) -> list:
    """Search OKTIMAS memory for projectlibre/projectlibre notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def projectlibre_projectlibre_get_info() -> dict:
    """Return projectlibre/projectlibre integration info for discovery/registry."""
    return {
        "name": "projectlibre/projectlibre",
        "repo": "https://github.com/projectlibre/projectlibre",
        "license": "unverified",
        "kind": "adapter",
        "available": _PROJECTLIBRE_PROJECTLIBRE_AVAILABLE,
        "load_error": _PROJECTLIBRE_PROJECTLIBRE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_projectlibre_projectlibre_available",
            "projectlibre_projectlibre_memory_add",
            "projectlibre_projectlibre_memory_search",
        ],
    }


__all__ = [
    "is_projectlibre_projectlibre_available",
    "projectlibre_projectlibre_memory_add",
    "projectlibre_projectlibre_memory_search",
    "projectlibre_projectlibre_get_info",
]

if _PROJECTLIBRE_PROJECTLIBRE_AVAILABLE:
    _logger.info("projectlibre/projectlibre adapter configured")
else:
    _logger.debug("projectlibre/projectlibre adapter not configured")
