"""gRPC integration for OKTIMAS.

gRPC (unverified) [531] — optional Python package bridge with OKTIMAS memory.
https://github.com/grpc/grpc

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GRPC_AVAILABLE = False
_GRPC_IMPORT_ERROR = None
try:
    import grpc  # type: ignore
    _GRPC_AVAILABLE = True
    _GRPC_IMPORT_ERROR = None
except BaseException as exc:
    _GRPC_AVAILABLE = False
    _GRPC_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.grpc")
_ENV_REQUIRED = ()


def is_grpc_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GRPC_AVAILABLE


def grpc_memory_add(text: str, namespace: str = "grpc") -> str:
    """Store a note in the OKTIMAS memory layer under the gRPC namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def grpc_memory_search(query: str, namespace: str = "grpc", k: int = 3) -> list:
    """Search OKTIMAS memory for gRPC notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def grpc_get_info() -> dict:
    """Return gRPC integration info for discovery/registry."""
    info = {
        "name": "gRPC",
        "repo": "https://github.com/grpc/grpc",
        "license": "unverified",
        "package": "grpcio",
        "available": _GRPC_AVAILABLE,
        "load_error": _GRPC_IMPORT_ERROR,
        "capabilities": [
            "is_grpc_available",
            "grpc_memory_add",
            "grpc_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_grpc_available",
    "grpc_memory_add",
    "grpc_memory_search",
    "grpc_get_info",
]

if _GRPC_AVAILABLE:
    _logger.info("gRPC integration loaded")
else:
    _logger.debug("gRPC not available - no-op bridge")
