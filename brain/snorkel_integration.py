"""Snorkel integration for OKTIMAS.

Snorkel (Apache-2.0) [B339] — optional Python package bridge with OKTIMAS memory.
https://github.com/snorkel-team/snorkel

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SNORKEL_AVAILABLE = False
_SNORKEL_IMPORT_ERROR = None
try:
    import snorkel  # type: ignore
    _SNORKEL_AVAILABLE = True
    _SNORKEL_IMPORT_ERROR = None
except Exception as exc:
    _SNORKEL_AVAILABLE = False
    _SNORKEL_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.snorkel")
_ENV_REQUIRED = ()


def is_snorkel_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SNORKEL_AVAILABLE


def snorkel_memory_add(text: str, namespace: str = "snorkel") -> str:
    """Store a note in the OKTIMAS memory layer under the Snorkel namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def snorkel_memory_search(query: str, namespace: str = "snorkel", k: int = 3) -> list:
    """Search OKTIMAS memory for Snorkel notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def snorkel_get_info() -> dict:
    """Return Snorkel integration info for discovery/registry."""
    info = {
        "name": "Snorkel",
        "repo": "https://github.com/snorkel-team/snorkel",
        "license": "Apache-2.0",
        "package": "snorkel",
        "available": _SNORKEL_AVAILABLE,
        "load_error": _SNORKEL_IMPORT_ERROR,
        "capabilities": [
            "is_snorkel_available",
            "snorkel_memory_add",
            "snorkel_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_snorkel_available",
    "snorkel_memory_add",
    "snorkel_memory_search",
    "snorkel_get_info",
]

if _SNORKEL_AVAILABLE:
    _logger.info("Snorkel integration loaded")
else:
    _logger.debug("Snorkel not available - no-op bridge")
