"""cnr-isti-vclab/PyMeshLab integration for OKTIMAS.

cnr-isti-vclab/PyMeshLab (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cnr-isti-vclab/PyMeshLab

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CNR_ISTI_VCLAB_PYMESHLAB_URL',)
_CNR_ISTI_VCLAB_PYMESHLAB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CNR_ISTI_VCLAB_PYMESHLAB_ENDPOINT = _val
        break
_CNR_ISTI_VCLAB_PYMESHLAB_AVAILABLE = bool(_CNR_ISTI_VCLAB_PYMESHLAB_ENDPOINT)
_CNR_ISTI_VCLAB_PYMESHLAB_IMPORT_ERROR = None if _CNR_ISTI_VCLAB_PYMESHLAB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cnr-isti-vclab/PyMeshLab adapter"
)


_logger = logging.getLogger("oktimas.cnr_isti_vclab_pymeshlab")


def is_cnr_isti_vclab_pymeshlab_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CNR_ISTI_VCLAB_PYMESHLAB_AVAILABLE


def cnr_isti_vclab_pymeshlab_memory_add(text: str, namespace: str = "cnr_isti_vclab_pymeshlab") -> str:
    """Store a note in the OKTIMAS memory layer under the cnr-isti-vclab/PyMeshLab namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cnr_isti_vclab_pymeshlab_memory_search(query: str, namespace: str = "cnr_isti_vclab_pymeshlab", k: int = 3) -> list:
    """Search OKTIMAS memory for cnr-isti-vclab/PyMeshLab notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cnr_isti_vclab_pymeshlab_get_info() -> dict:
    """Return cnr-isti-vclab/PyMeshLab integration info for discovery/registry."""
    return {
        "name": "cnr-isti-vclab/PyMeshLab",
        "repo": "https://github.com/cnr-isti-vclab/PyMeshLab",
        "license": "unverified",
        "kind": "adapter",
        "available": _CNR_ISTI_VCLAB_PYMESHLAB_AVAILABLE,
        "load_error": _CNR_ISTI_VCLAB_PYMESHLAB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cnr_isti_vclab_pymeshlab_available",
            "cnr_isti_vclab_pymeshlab_memory_add",
            "cnr_isti_vclab_pymeshlab_memory_search",
        ],
    }


__all__ = [
    "is_cnr_isti_vclab_pymeshlab_available",
    "cnr_isti_vclab_pymeshlab_memory_add",
    "cnr_isti_vclab_pymeshlab_memory_search",
    "cnr_isti_vclab_pymeshlab_get_info",
]

if _CNR_ISTI_VCLAB_PYMESHLAB_AVAILABLE:
    _logger.info("cnr-isti-vclab/PyMeshLab adapter configured")
else:
    _logger.debug("cnr-isti-vclab/PyMeshLab adapter not configured")
