"""GOAT SDK integration for OKTIMAS.

GOAT SDK (unverified) [489] — optional Python package bridge with OKTIMAS memory.
https://github.com/goat-sdk/goat

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GOAT_SDK_AVAILABLE = False
_GOAT_SDK_IMPORT_ERROR = None
try:
    import goat  # type: ignore  # pip package: goat-sdk
    _GOAT_SDK_AVAILABLE = True
    _GOAT_SDK_IMPORT_ERROR = None
except BaseException as exc:
    _GOAT_SDK_AVAILABLE = False
    _GOAT_SDK_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.goat_sdk")
_ENV_REQUIRED = ('GOAT_SDK_URL',)


def is_goat_sdk_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GOAT_SDK_AVAILABLE


def goat_sdk_memory_add(text: str, namespace: str = "goat_sdk") -> str:
    """Store a note in the OKTIMAS memory layer under the GOAT SDK namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def goat_sdk_memory_search(query: str, namespace: str = "goat_sdk", k: int = 3) -> list:
    """Search OKTIMAS memory for GOAT SDK notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def goat_sdk_get_info() -> dict:
    """Return GOAT SDK integration info for discovery/registry."""
    info = {
        "name": "GOAT SDK",
        "repo": "https://github.com/goat-sdk/goat",
        "license": "unverified",
        "package": "goat-sdk",
        "available": _GOAT_SDK_AVAILABLE,
        "load_error": _GOAT_SDK_IMPORT_ERROR,
        "capabilities": [
            "is_goat_sdk_available",
            "goat_sdk_memory_add",
            "goat_sdk_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_goat_sdk_available",
    "goat_sdk_memory_add",
    "goat_sdk_memory_search",
    "goat_sdk_get_info",
]

if _GOAT_SDK_AVAILABLE:
    _logger.info("GOAT SDK integration loaded")
else:
    _logger.debug("GOAT SDK not available - no-op bridge")
