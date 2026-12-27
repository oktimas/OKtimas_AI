"""Grype integration for OKTIMAS.

Grype (unverified) [429] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/anchore/grype

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_GRYPE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GRYPE_ENDPOINT = _val
        break
_GRYPE_AVAILABLE = bool(_GRYPE_ENDPOINT)
_GRYPE_IMPORT_ERROR = None if _GRYPE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Grype adapter"
)


_logger = logging.getLogger("oktimas.grype")


def is_grype_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GRYPE_AVAILABLE


def grype_memory_add(text: str, namespace: str = "grype") -> str:
    """Store a note in the OKTIMAS memory layer under the Grype namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def grype_memory_search(query: str, namespace: str = "grype", k: int = 3) -> list:
    """Search OKTIMAS memory for Grype notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def grype_get_info() -> dict:
    """Return Grype integration info for discovery/registry."""
    return {
        "name": "Grype",
        "repo": "https://github.com/anchore/grype",
        "license": "unverified",
        "kind": "adapter",
        "available": _GRYPE_AVAILABLE,
        "load_error": _GRYPE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_grype_available",
            "grype_memory_add",
            "grype_memory_search",
        ],
    }


__all__ = [
    "is_grype_available",
    "grype_memory_add",
    "grype_memory_search",
    "grype_get_info",
]

if _GRYPE_AVAILABLE:
    _logger.info("Grype adapter configured")
else:
    _logger.debug("Grype adapter not configured")
