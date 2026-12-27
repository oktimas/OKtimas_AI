"""DOLFINx integration for OKTIMAS.

DOLFINx (unverified) [884] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/FEniCS/dolfinx

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DOLFINX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DOLFINX_ENDPOINT = _val
        break
_DOLFINX_AVAILABLE = bool(_DOLFINX_ENDPOINT)
_DOLFINX_IMPORT_ERROR = None if _DOLFINX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DOLFINx adapter"
)


_logger = logging.getLogger("oktimas.dolfinx")


def is_dolfinx_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DOLFINX_AVAILABLE


def dolfinx_memory_add(text: str, namespace: str = "dolfinx") -> str:
    """Store a note in the OKTIMAS memory layer under the DOLFINx namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dolfinx_memory_search(query: str, namespace: str = "dolfinx", k: int = 3) -> list:
    """Search OKTIMAS memory for DOLFINx notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dolfinx_get_info() -> dict:
    """Return DOLFINx integration info for discovery/registry."""
    return {
        "name": "DOLFINx",
        "repo": "https://github.com/FEniCS/dolfinx",
        "license": "unverified",
        "kind": "adapter",
        "available": _DOLFINX_AVAILABLE,
        "load_error": _DOLFINX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dolfinx_available",
            "dolfinx_memory_add",
            "dolfinx_memory_search",
        ],
    }


__all__ = [
    "is_dolfinx_available",
    "dolfinx_memory_add",
    "dolfinx_memory_search",
    "dolfinx_get_info",
]

if _DOLFINX_AVAILABLE:
    _logger.info("DOLFINx adapter configured")
else:
    _logger.debug("DOLFINx adapter not configured")
