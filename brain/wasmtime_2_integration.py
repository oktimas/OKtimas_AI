"""Wasmtime integration for OKTIMAS.

Wasmtime (unverified) [368] — optional Python package bridge with OKTIMAS memory.
https://github.com/bytecodealliance/wasmtime

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_WASMTIME_2_AVAILABLE = False
_WASMTIME_2_IMPORT_ERROR = None
try:
    import wasmtime  # type: ignore
    _WASMTIME_2_AVAILABLE = True
    _WASMTIME_2_IMPORT_ERROR = None
except BaseException as exc:
    _WASMTIME_2_AVAILABLE = False
    _WASMTIME_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.wasmtime_2")
_ENV_REQUIRED = ('WASMTIME_2_URL',)


def is_wasmtime_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _WASMTIME_2_AVAILABLE


def wasmtime_2_memory_add(text: str, namespace: str = "wasmtime_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Wasmtime namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wasmtime_2_memory_search(query: str, namespace: str = "wasmtime_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Wasmtime notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wasmtime_2_get_info() -> dict:
    """Return Wasmtime integration info for discovery/registry."""
    info = {
        "name": "Wasmtime",
        "repo": "https://github.com/bytecodealliance/wasmtime",
        "license": "unverified",
        "package": "wasmtime",
        "available": _WASMTIME_2_AVAILABLE,
        "load_error": _WASMTIME_2_IMPORT_ERROR,
        "capabilities": [
            "is_wasmtime_2_available",
            "wasmtime_2_memory_add",
            "wasmtime_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_wasmtime_2_available",
    "wasmtime_2_memory_add",
    "wasmtime_2_memory_search",
    "wasmtime_2_get_info",
]

if _WASMTIME_2_AVAILABLE:
    _logger.info("Wasmtime integration loaded")
else:
    _logger.debug("Wasmtime not available - no-op bridge")
