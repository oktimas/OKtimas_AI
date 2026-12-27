"""Open3D integration for OKTIMAS.

Open3D (license NOASSERTION) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/isl-org/open3d

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ISL_ORG_OPEN3D_URL',)
_ISL_ORG_OPEN3D_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ISL_ORG_OPEN3D_ENDPOINT = _val
        break
_ISL_ORG_OPEN3D_AVAILABLE = bool(_ISL_ORG_OPEN3D_ENDPOINT)
_ISL_ORG_OPEN3D_IMPORT_ERROR = None if _ISL_ORG_OPEN3D_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Open3D adapter"
)


_logger = logging.getLogger("oktimas.isl_org_open3d")


def is_isl_org_open3d_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ISL_ORG_OPEN3D_AVAILABLE


def isl_org_open3d_memory_add(text: str, namespace: str = "isl_org_open3d") -> str:
    """Store a note in the OKTIMAS memory layer under the Open3D namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def isl_org_open3d_memory_search(query: str, namespace: str = "isl_org_open3d", k: int = 3) -> list:
    """Search OKTIMAS memory for Open3D notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def isl_org_open3d_get_info() -> dict:
    """Return Open3D integration info for discovery/registry."""
    return {
        "name": "Open3D",
        "repo": "https://github.com/isl-org/open3d",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _ISL_ORG_OPEN3D_AVAILABLE,
        "load_error": _ISL_ORG_OPEN3D_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_isl_org_open3d_available",
            "isl_org_open3d_memory_add",
            "isl_org_open3d_memory_search",
        ],
    }


__all__ = [
    "is_isl_org_open3d_available",
    "isl_org_open3d_memory_add",
    "isl_org_open3d_memory_search",
    "isl_org_open3d_get_info",
]

if _ISL_ORG_OPEN3D_AVAILABLE:
    _logger.info("Open3D adapter configured")
else:
    _logger.debug("Open3D adapter not configured")
