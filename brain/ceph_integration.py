"""Ceph integration for OKTIMAS.

Ceph (LGPL-2.1) [B291] — optional Python package bridge with OKTIMAS memory.
https://github.com/ceph/ceph

License: LGPL-2.1. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CEPH_AVAILABLE = False
_CEPH_IMPORT_ERROR = None
try:
    import rados  # type: ignore
    _CEPH_AVAILABLE = True
    _CEPH_IMPORT_ERROR = None
except Exception as exc:
    _CEPH_AVAILABLE = False
    _CEPH_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.ceph")
_ENV_REQUIRED = ('CEPH_CONF',)


def is_ceph_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CEPH_AVAILABLE


def ceph_memory_add(text: str, namespace: str = "ceph") -> str:
    """Store a note in the OKTIMAS memory layer under the Ceph namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ceph_memory_search(query: str, namespace: str = "ceph", k: int = 3) -> list:
    """Search OKTIMAS memory for Ceph notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ceph_get_info() -> dict:
    """Return Ceph integration info for discovery/registry."""
    info = {
        "name": "Ceph",
        "repo": "https://github.com/ceph/ceph",
        "license": "LGPL-2.1",
        "package": "rados",
        "available": _CEPH_AVAILABLE,
        "load_error": _CEPH_IMPORT_ERROR,
        "capabilities": [
            "is_ceph_available",
            "ceph_memory_add",
            "ceph_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_ceph_available",
    "ceph_memory_add",
    "ceph_memory_search",
    "ceph_get_info",
]

if _CEPH_AVAILABLE:
    _logger.info("Ceph integration loaded")
else:
    _logger.debug("Ceph not available - no-op bridge")
