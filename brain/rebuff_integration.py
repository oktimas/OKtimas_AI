"""Rebuff integration for OKTIMAS.

Rebuff (Apache-2.0) [B219] — optional Python package bridge with OKTIMAS memory.
https://github.com/protectai/rebuff

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_REBUFF_AVAILABLE = False
_REBUFF_IMPORT_ERROR = None
try:
    import rebuff  # type: ignore
    _REBUFF_AVAILABLE = True
    _REBUFF_IMPORT_ERROR = None
except Exception as exc:
    _REBUFF_AVAILABLE = False
    _REBUFF_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.rebuff")
_ENV_REQUIRED = ()


def is_rebuff_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _REBUFF_AVAILABLE


def rebuff_memory_add(text: str, namespace: str = "rebuff") -> str:
    """Store a note in the OKTIMAS memory layer under the Rebuff namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rebuff_memory_search(query: str, namespace: str = "rebuff", k: int = 3) -> list:
    """Search OKTIMAS memory for Rebuff notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rebuff_get_info() -> dict:
    """Return Rebuff integration info for discovery/registry."""
    info = {
        "name": "Rebuff",
        "repo": "https://github.com/protectai/rebuff",
        "license": "Apache-2.0",
        "package": "rebuff",
        "available": _REBUFF_AVAILABLE,
        "load_error": _REBUFF_IMPORT_ERROR,
        "capabilities": [
            "is_rebuff_available",
            "rebuff_memory_add",
            "rebuff_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_rebuff_available",
    "rebuff_memory_add",
    "rebuff_memory_search",
    "rebuff_get_info",
]

if _REBUFF_AVAILABLE:
    _logger.info("Rebuff integration loaded")
else:
    _logger.debug("Rebuff not available - no-op bridge")
