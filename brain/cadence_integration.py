"""Cadence integration for OKTIMAS.

Cadence (unverified) [566] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cadence-workflow/cadence

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CADENCE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CADENCE_ENDPOINT = _val
        break
_CADENCE_AVAILABLE = bool(_CADENCE_ENDPOINT)
_CADENCE_IMPORT_ERROR = None if _CADENCE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Cadence adapter"
)


_logger = logging.getLogger("oktimas.cadence")


def is_cadence_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CADENCE_AVAILABLE


def cadence_memory_add(text: str, namespace: str = "cadence") -> str:
    """Store a note in the OKTIMAS memory layer under the Cadence namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cadence_memory_search(query: str, namespace: str = "cadence", k: int = 3) -> list:
    """Search OKTIMAS memory for Cadence notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cadence_get_info() -> dict:
    """Return Cadence integration info for discovery/registry."""
    return {
        "name": "Cadence",
        "repo": "https://github.com/cadence-workflow/cadence",
        "license": "unverified",
        "kind": "adapter",
        "available": _CADENCE_AVAILABLE,
        "load_error": _CADENCE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cadence_available",
            "cadence_memory_add",
            "cadence_memory_search",
        ],
    }


__all__ = [
    "is_cadence_available",
    "cadence_memory_add",
    "cadence_memory_search",
    "cadence_get_info",
]

if _CADENCE_AVAILABLE:
    _logger.info("Cadence adapter configured")
else:
    _logger.debug("Cadence adapter not configured")
