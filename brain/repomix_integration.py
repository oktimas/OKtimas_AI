"""Repomix integration for OKTIMAS.

Repomix (unverified) [465] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/yamadashy/repomix

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_REPOMIX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REPOMIX_ENDPOINT = _val
        break
_REPOMIX_AVAILABLE = bool(_REPOMIX_ENDPOINT)
_REPOMIX_IMPORT_ERROR = None if _REPOMIX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Repomix adapter"
)


_logger = logging.getLogger("oktimas.repomix")


def is_repomix_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REPOMIX_AVAILABLE


def repomix_memory_add(text: str, namespace: str = "repomix") -> str:
    """Store a note in the OKTIMAS memory layer under the Repomix namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def repomix_memory_search(query: str, namespace: str = "repomix", k: int = 3) -> list:
    """Search OKTIMAS memory for Repomix notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def repomix_get_info() -> dict:
    """Return Repomix integration info for discovery/registry."""
    return {
        "name": "Repomix",
        "repo": "https://github.com/yamadashy/repomix",
        "license": "unverified",
        "kind": "adapter",
        "available": _REPOMIX_AVAILABLE,
        "load_error": _REPOMIX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_repomix_available",
            "repomix_memory_add",
            "repomix_memory_search",
        ],
    }


__all__ = [
    "is_repomix_available",
    "repomix_memory_add",
    "repomix_memory_search",
    "repomix_get_info",
]

if _REPOMIX_AVAILABLE:
    _logger.info("Repomix adapter configured")
else:
    _logger.debug("Repomix adapter not configured")
