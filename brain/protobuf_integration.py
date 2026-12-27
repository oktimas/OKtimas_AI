"""Protobuf integration for OKTIMAS.

Protobuf (3-Clause BSD License) [532] — optional Python package bridge with OKTIMAS memory.
https://github.com/protocolbuffers/protobuf

License: 3-Clause BSD License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PROTOBUF_AVAILABLE = False
_PROTOBUF_IMPORT_ERROR = None
try:
    import google.protobuf  # type: ignore
    _PROTOBUF_AVAILABLE = True
    _PROTOBUF_IMPORT_ERROR = None
except BaseException as exc:
    _PROTOBUF_AVAILABLE = False
    _PROTOBUF_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.protobuf")
_ENV_REQUIRED = ()


def is_protobuf_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PROTOBUF_AVAILABLE


def protobuf_memory_add(text: str, namespace: str = "protobuf") -> str:
    """Store a note in the OKTIMAS memory layer under the Protobuf namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def protobuf_memory_search(query: str, namespace: str = "protobuf", k: int = 3) -> list:
    """Search OKTIMAS memory for Protobuf notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def protobuf_get_info() -> dict:
    """Return Protobuf integration info for discovery/registry."""
    info = {
        "name": "Protobuf",
        "repo": "https://github.com/protocolbuffers/protobuf",
        "license": "3-Clause BSD License",
        "package": "protobuf",
        "available": _PROTOBUF_AVAILABLE,
        "load_error": _PROTOBUF_IMPORT_ERROR,
        "capabilities": [
            "is_protobuf_available",
            "protobuf_memory_add",
            "protobuf_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_protobuf_available",
    "protobuf_memory_add",
    "protobuf_memory_search",
    "protobuf_get_info",
]

if _PROTOBUF_AVAILABLE:
    _logger.info("Protobuf integration loaded")
else:
    _logger.debug("Protobuf not available - no-op bridge")
