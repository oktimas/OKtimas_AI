"""Flux integration for OKTIMAS.

Flux (unverified) [378] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fluxcd/flux2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FLUX2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FLUX2_ENDPOINT = _val
        break
_FLUX2_AVAILABLE = bool(_FLUX2_ENDPOINT)
_FLUX2_IMPORT_ERROR = None if _FLUX2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Flux adapter"
)


_logger = logging.getLogger("oktimas.flux2")


def is_flux2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FLUX2_AVAILABLE


def flux2_memory_add(text: str, namespace: str = "flux2") -> str:
    """Store a note in the OKTIMAS memory layer under the Flux namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def flux2_memory_search(query: str, namespace: str = "flux2", k: int = 3) -> list:
    """Search OKTIMAS memory for Flux notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def flux2_get_info() -> dict:
    """Return Flux integration info for discovery/registry."""
    return {
        "name": "Flux",
        "repo": "https://github.com/fluxcd/flux2",
        "license": "unverified",
        "kind": "adapter",
        "available": _FLUX2_AVAILABLE,
        "load_error": _FLUX2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_flux2_available",
            "flux2_memory_add",
            "flux2_memory_search",
        ],
    }


__all__ = [
    "is_flux2_available",
    "flux2_memory_add",
    "flux2_memory_search",
    "flux2_get_info",
]

if _FLUX2_AVAILABLE:
    _logger.info("Flux adapter configured")
else:
    _logger.debug("Flux adapter not configured")
