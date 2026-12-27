"""gVisor integration for OKTIMAS.

Provides gVisor sandbox awareness: a user-space kernel that isolates container
workloads for safer agent code execution.

License: Apache 2.0 (compatible with OKTIMAS)
Original: https://github.com/gvisor/gvisor
"""

from __future__ import annotations

import logging
import shutil

# gVisor - check for runsc binary
_GVISOR_AVAILABLE = False
try:
    _GVISOR_AVAILABLE = shutil.which("runsc") is not None
except Exception:
    _GVISOR_AVAILABLE = False

_logger = logging.getLogger("oktimas.gvisor")


def is_gvisor_available() -> bool:
    """Check if the `runsc` (gVisor) runtime is on PATH."""
    return _GVISOR_AVAILABLE


def gvisor_get_info() -> dict:
    """Return gVisor integration info."""
    return {
        "name": "gVisor",
        "url": "https://github.com/gvisor/gvisor",
        "license": "Apache-2.0",
        "available": _GVISOR_AVAILABLE,
        "runtime": "runsc",
        "kind": "user-space kernel sandbox",
        "functions": [
            "is_gvisor_available",
            "gvisor_get_info",
            "gvisor_memory_add",
            "gvisor_memory_search",
        ],
    }


def gvisor_memory_add(text: str, namespace: str = "gvisor") -> str:
    """Store a sandbox note in the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gvisor_memory_search(query: str, namespace: str = "gvisor", k: int = 3) -> list:
    """Search sandbox notes via the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_gvisor_available",
    "gvisor_get_info",
    "gvisor_memory_add",
    "gvisor_memory_search",
]

if _GVISOR_AVAILABLE:
    _logger.info("gVisor integration loaded successfully")
else:
    _logger.debug("runsc not found - integration is no-op")