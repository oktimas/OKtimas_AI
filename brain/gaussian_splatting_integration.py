"""3D Gaussian Splatting integration for OKTIMAS.

3D Gaussian Splatting (unverified) [864] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/graphdeco-inria/gaussian-splatting

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_GAUSSIAN_SPLATTING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GAUSSIAN_SPLATTING_ENDPOINT = _val
        break
_GAUSSIAN_SPLATTING_AVAILABLE = bool(_GAUSSIAN_SPLATTING_ENDPOINT)
_GAUSSIAN_SPLATTING_IMPORT_ERROR = None if _GAUSSIAN_SPLATTING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the 3D Gaussian Splatting adapter"
)


_logger = logging.getLogger("oktimas.gaussian_splatting")


def is_gaussian_splatting_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GAUSSIAN_SPLATTING_AVAILABLE


def gaussian_splatting_memory_add(text: str, namespace: str = "gaussian_splatting") -> str:
    """Store a note in the OKTIMAS memory layer under the 3D Gaussian Splatting namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gaussian_splatting_memory_search(query: str, namespace: str = "gaussian_splatting", k: int = 3) -> list:
    """Search OKTIMAS memory for 3D Gaussian Splatting notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gaussian_splatting_get_info() -> dict:
    """Return 3D Gaussian Splatting integration info for discovery/registry."""
    return {
        "name": "3D Gaussian Splatting",
        "repo": "https://github.com/graphdeco-inria/gaussian-splatting",
        "license": "unverified",
        "kind": "adapter",
        "available": _GAUSSIAN_SPLATTING_AVAILABLE,
        "load_error": _GAUSSIAN_SPLATTING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gaussian_splatting_available",
            "gaussian_splatting_memory_add",
            "gaussian_splatting_memory_search",
        ],
    }


__all__ = [
    "is_gaussian_splatting_available",
    "gaussian_splatting_memory_add",
    "gaussian_splatting_memory_search",
    "gaussian_splatting_get_info",
]

if _GAUSSIAN_SPLATTING_AVAILABLE:
    _logger.info("3D Gaussian Splatting adapter configured")
else:
    _logger.debug("3D Gaussian Splatting adapter not configured")
