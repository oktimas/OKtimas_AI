"""Metric3D integration for OKTIMAS.

Metric3D (unverified) [148] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/YvanYin/Metric3D

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('METRIC3D_URL',)
_METRIC3D_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _METRIC3D_ENDPOINT = _val
        break
_METRIC3D_AVAILABLE = bool(_METRIC3D_ENDPOINT)
_METRIC3D_IMPORT_ERROR = None if _METRIC3D_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Metric3D adapter"
)


_logger = logging.getLogger("oktimas.metric3d")


def is_metric3d_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _METRIC3D_AVAILABLE


def metric3d_memory_add(text: str, namespace: str = "metric3d") -> str:
    """Store a note in the OKTIMAS memory layer under the Metric3D namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def metric3d_memory_search(query: str, namespace: str = "metric3d", k: int = 3) -> list:
    """Search OKTIMAS memory for Metric3D notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def metric3d_get_info() -> dict:
    """Return Metric3D integration info for discovery/registry."""
    return {
        "name": "Metric3D",
        "repo": "https://github.com/YvanYin/Metric3D",
        "license": "unverified",
        "kind": "adapter",
        "available": _METRIC3D_AVAILABLE,
        "load_error": _METRIC3D_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_metric3d_available",
            "metric3d_memory_add",
            "metric3d_memory_search",
        ],
    }


__all__ = [
    "is_metric3d_available",
    "metric3d_memory_add",
    "metric3d_memory_search",
    "metric3d_get_info",
]

if _METRIC3D_AVAILABLE:
    _logger.info("Metric3D adapter configured")
else:
    _logger.debug("Metric3D adapter not configured")
