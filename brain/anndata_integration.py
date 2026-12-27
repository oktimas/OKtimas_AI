"""AnnData integration for OKTIMAS.

AnnData (unverified) [1007] — optional Python package bridge with OKTIMAS memory.
https://github.com/scverse/anndata

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ANNDATA_AVAILABLE = False
_ANNDATA_IMPORT_ERROR = None
try:
    import anndata  # type: ignore
    _ANNDATA_AVAILABLE = True
    _ANNDATA_IMPORT_ERROR = None
except BaseException as exc:
    _ANNDATA_AVAILABLE = False
    _ANNDATA_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.anndata")
_ENV_REQUIRED = ()


def is_anndata_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ANNDATA_AVAILABLE


def anndata_memory_add(text: str, namespace: str = "anndata") -> str:
    """Store a note in the OKTIMAS memory layer under the AnnData namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def anndata_memory_search(query: str, namespace: str = "anndata", k: int = 3) -> list:
    """Search OKTIMAS memory for AnnData notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def anndata_get_info() -> dict:
    """Return AnnData integration info for discovery/registry."""
    info = {
        "name": "AnnData",
        "repo": "https://github.com/scverse/anndata",
        "license": "unverified",
        "package": "anndata",
        "available": _ANNDATA_AVAILABLE,
        "load_error": _ANNDATA_IMPORT_ERROR,
        "capabilities": [
            "is_anndata_available",
            "anndata_memory_add",
            "anndata_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_anndata_available",
    "anndata_memory_add",
    "anndata_memory_search",
    "anndata_get_info",
]

if _ANNDATA_AVAILABLE:
    _logger.info("AnnData integration loaded")
else:
    _logger.debug("AnnData not available - no-op bridge")
