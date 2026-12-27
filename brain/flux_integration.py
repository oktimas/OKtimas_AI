"""FLUX integration for OKTIMAS.

FLUX (unverified) [915] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/black-forest-labs/flux

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FLUX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FLUX_ENDPOINT = _val
        break
_FLUX_AVAILABLE = bool(_FLUX_ENDPOINT)
_FLUX_IMPORT_ERROR = None if _FLUX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the FLUX adapter"
)


_logger = logging.getLogger("oktimas.flux")


def is_flux_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FLUX_AVAILABLE


def flux_memory_add(text: str, namespace: str = "flux") -> str:
    """Store a note in the OKTIMAS memory layer under the FLUX namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def flux_memory_search(query: str, namespace: str = "flux", k: int = 3) -> list:
    """Search OKTIMAS memory for FLUX notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def flux_get_info() -> dict:
    """Return FLUX integration info for discovery/registry."""
    return {
        "name": "FLUX",
        "repo": "https://github.com/black-forest-labs/flux",
        "license": "unverified",
        "kind": "adapter",
        "available": _FLUX_AVAILABLE,
        "load_error": _FLUX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_flux_available",
            "flux_memory_add",
            "flux_memory_search",
        ],
    }


__all__ = [
    "is_flux_available",
    "flux_memory_add",
    "flux_memory_search",
    "flux_get_info",
]

if _FLUX_AVAILABLE:
    _logger.info("FLUX adapter configured")
else:
    _logger.debug("FLUX adapter not configured")
