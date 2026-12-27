"""opcua-asyncio integration for OKTIMAS.

opcua-asyncio (GNU Lesser General Public License v3 or later) [809] — optional Python package bridge with OKTIMAS memory.
https://github.com/FreeOpcUa/opcua-asyncio

License: GNU Lesser General Public License v3 or later. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OPCUA_ASYNCIO_AVAILABLE = False
_OPCUA_ASYNCIO_IMPORT_ERROR = None
try:
    import asyncua  # type: ignore
    _OPCUA_ASYNCIO_AVAILABLE = True
    _OPCUA_ASYNCIO_IMPORT_ERROR = None
except BaseException as exc:
    _OPCUA_ASYNCIO_AVAILABLE = False
    _OPCUA_ASYNCIO_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.opcua_asyncio")
_ENV_REQUIRED = ()


def is_opcua_asyncio_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OPCUA_ASYNCIO_AVAILABLE


def opcua_asyncio_memory_add(text: str, namespace: str = "opcua_asyncio") -> str:
    """Store a note in the OKTIMAS memory layer under the opcua-asyncio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opcua_asyncio_memory_search(query: str, namespace: str = "opcua_asyncio", k: int = 3) -> list:
    """Search OKTIMAS memory for opcua-asyncio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opcua_asyncio_get_info() -> dict:
    """Return opcua-asyncio integration info for discovery/registry."""
    info = {
        "name": "opcua-asyncio",
        "repo": "https://github.com/FreeOpcUa/opcua-asyncio",
        "license": "GNU Lesser General Public License v3 or later",
        "package": "asyncua",
        "available": _OPCUA_ASYNCIO_AVAILABLE,
        "load_error": _OPCUA_ASYNCIO_IMPORT_ERROR,
        "capabilities": [
            "is_opcua_asyncio_available",
            "opcua_asyncio_memory_add",
            "opcua_asyncio_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_opcua_asyncio_available",
    "opcua_asyncio_memory_add",
    "opcua_asyncio_memory_search",
    "opcua_asyncio_get_info",
]

if _OPCUA_ASYNCIO_AVAILABLE:
    _logger.info("opcua-asyncio integration loaded")
else:
    _logger.debug("opcua-asyncio not available - no-op bridge")
