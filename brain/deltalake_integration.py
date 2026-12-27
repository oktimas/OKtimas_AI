"""Delta Lake integration for OKTIMAS.

Delta Lake (Apache-2.0) [B282] — optional Python package bridge with OKTIMAS memory.
https://github.com/delta-io/delta

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DELTALAKE_AVAILABLE = False
_DELTALAKE_IMPORT_ERROR = None
try:
    import deltalake  # type: ignore
    _DELTALAKE_AVAILABLE = True
    _DELTALAKE_IMPORT_ERROR = None
except Exception as exc:
    _DELTALAKE_AVAILABLE = False
    _DELTALAKE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.deltalake")
_ENV_REQUIRED = ()


def is_deltalake_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DELTALAKE_AVAILABLE


def deltalake_memory_add(text: str, namespace: str = "deltalake") -> str:
    """Store a note in the OKTIMAS memory layer under the Delta Lake namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deltalake_memory_search(query: str, namespace: str = "deltalake", k: int = 3) -> list:
    """Search OKTIMAS memory for Delta Lake notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deltalake_get_info() -> dict:
    """Return Delta Lake integration info for discovery/registry."""
    info = {
        "name": "Delta Lake",
        "repo": "https://github.com/delta-io/delta",
        "license": "Apache-2.0",
        "package": "deltalake",
        "available": _DELTALAKE_AVAILABLE,
        "load_error": _DELTALAKE_IMPORT_ERROR,
        "capabilities": [
            "is_deltalake_available",
            "deltalake_memory_add",
            "deltalake_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_deltalake_available",
    "deltalake_memory_add",
    "deltalake_memory_search",
    "deltalake_get_info",
]

if _DELTALAKE_AVAILABLE:
    _logger.info("Delta Lake integration loaded")
else:
    _logger.debug("Delta Lake not available - no-op bridge")
