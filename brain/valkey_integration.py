"""Valkey integration for OKTIMAS.

Valkey (MIT License) [454] — optional Python package bridge with OKTIMAS memory.
https://github.com/valkey-io/valkey

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_VALKEY_AVAILABLE = False
_VALKEY_IMPORT_ERROR = None
try:
    import valkey  # type: ignore
    _VALKEY_AVAILABLE = True
    _VALKEY_IMPORT_ERROR = None
except BaseException as exc:
    _VALKEY_AVAILABLE = False
    _VALKEY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.valkey")
_ENV_REQUIRED = ('VALKEY_URL',)


def is_valkey_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _VALKEY_AVAILABLE


def valkey_memory_add(text: str, namespace: str = "valkey") -> str:
    """Store a note in the OKTIMAS memory layer under the Valkey namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def valkey_memory_search(query: str, namespace: str = "valkey", k: int = 3) -> list:
    """Search OKTIMAS memory for Valkey notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def valkey_get_info() -> dict:
    """Return Valkey integration info for discovery/registry."""
    info = {
        "name": "Valkey",
        "repo": "https://github.com/valkey-io/valkey",
        "license": "MIT License",
        "package": "valkey",
        "available": _VALKEY_AVAILABLE,
        "load_error": _VALKEY_IMPORT_ERROR,
        "capabilities": [
            "is_valkey_available",
            "valkey_memory_add",
            "valkey_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_valkey_available",
    "valkey_memory_add",
    "valkey_memory_search",
    "valkey_get_info",
]

if _VALKEY_AVAILABLE:
    _logger.info("Valkey integration loaded")
else:
    _logger.debug("Valkey not available - no-op bridge")
