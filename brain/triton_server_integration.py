"""Triton Inference Server integration for OKTIMAS.

Triton Inference Server (BSD-3-Clause) [337] — optional Python package bridge with OKTIMAS memory.
https://github.com/triton-inference-server/server

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TRITON_SERVER_AVAILABLE = False
_TRITON_SERVER_IMPORT_ERROR = None
try:
    import tritonclient  # type: ignore
    _TRITON_SERVER_AVAILABLE = True
    _TRITON_SERVER_IMPORT_ERROR = None
except Exception as exc:
    _TRITON_SERVER_AVAILABLE = False
    _TRITON_SERVER_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.triton_server")
_ENV_REQUIRED = ('TRITON_URL',)


def is_triton_server_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TRITON_SERVER_AVAILABLE


def triton_server_memory_add(text: str, namespace: str = "triton_server") -> str:
    """Store a note in the OKTIMAS memory layer under the Triton Inference Server namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def triton_server_memory_search(query: str, namespace: str = "triton_server", k: int = 3) -> list:
    """Search OKTIMAS memory for Triton Inference Server notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def triton_server_get_info() -> dict:
    """Return Triton Inference Server integration info for discovery/registry."""
    info = {
        "name": "Triton Inference Server",
        "repo": "https://github.com/triton-inference-server/server",
        "license": "BSD-3-Clause",
        "package": "tritonclient",
        "available": _TRITON_SERVER_AVAILABLE,
        "load_error": _TRITON_SERVER_IMPORT_ERROR,
        "capabilities": [
            "is_triton_server_available",
            "triton_server_memory_add",
            "triton_server_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_triton_server_available",
    "triton_server_memory_add",
    "triton_server_memory_search",
    "triton_server_get_info",
]

if _TRITON_SERVER_AVAILABLE:
    _logger.info("Triton Inference Server integration loaded")
else:
    _logger.debug("Triton Inference Server not available - no-op bridge")
