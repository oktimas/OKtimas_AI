"""SPECFEM/specfem3d integration for OKTIMAS.

SPECFEM/specfem3d (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/SPECFEM/specfem3d

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SPECFEM_SPECFEM3D_URL',)
_SPECFEM_SPECFEM3D_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SPECFEM_SPECFEM3D_ENDPOINT = _val
        break
_SPECFEM_SPECFEM3D_AVAILABLE = bool(_SPECFEM_SPECFEM3D_ENDPOINT)
_SPECFEM_SPECFEM3D_IMPORT_ERROR = None if _SPECFEM_SPECFEM3D_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SPECFEM/specfem3d adapter"
)


_logger = logging.getLogger("oktimas.specfem_specfem3d")


def is_specfem_specfem3d_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SPECFEM_SPECFEM3D_AVAILABLE


def specfem_specfem3d_memory_add(text: str, namespace: str = "specfem_specfem3d") -> str:
    """Store a note in the OKTIMAS memory layer under the SPECFEM/specfem3d namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def specfem_specfem3d_memory_search(query: str, namespace: str = "specfem_specfem3d", k: int = 3) -> list:
    """Search OKTIMAS memory for SPECFEM/specfem3d notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def specfem_specfem3d_get_info() -> dict:
    """Return SPECFEM/specfem3d integration info for discovery/registry."""
    return {
        "name": "SPECFEM/specfem3d",
        "repo": "https://github.com/SPECFEM/specfem3d",
        "license": "unverified",
        "kind": "adapter",
        "available": _SPECFEM_SPECFEM3D_AVAILABLE,
        "load_error": _SPECFEM_SPECFEM3D_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_specfem_specfem3d_available",
            "specfem_specfem3d_memory_add",
            "specfem_specfem3d_memory_search",
        ],
    }


__all__ = [
    "is_specfem_specfem3d_available",
    "specfem_specfem3d_memory_add",
    "specfem_specfem3d_memory_search",
    "specfem_specfem3d_get_info",
]

if _SPECFEM_SPECFEM3D_AVAILABLE:
    _logger.info("SPECFEM/specfem3d adapter configured")
else:
    _logger.debug("SPECFEM/specfem3d adapter not configured")
