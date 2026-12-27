"""SAELens integration for OKTIMAS.

SAELens (MIT) [B233] — optional Python package bridge with OKTIMAS memory.
https://github.com/jbloomAus/SAELens

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SAELENS_AVAILABLE = False
_SAELENS_IMPORT_ERROR = None
try:
    import saelens  # type: ignore
    _SAELENS_AVAILABLE = True
    _SAELENS_IMPORT_ERROR = None
except Exception as exc:
    _SAELENS_AVAILABLE = False
    _SAELENS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.saelens")
_ENV_REQUIRED = ()


def is_saelens_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SAELENS_AVAILABLE


def saelens_memory_add(text: str, namespace: str = "saelens") -> str:
    """Store a note in the OKTIMAS memory layer under the SAELens namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def saelens_memory_search(query: str, namespace: str = "saelens", k: int = 3) -> list:
    """Search OKTIMAS memory for SAELens notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def saelens_get_info() -> dict:
    """Return SAELens integration info for discovery/registry."""
    info = {
        "name": "SAELens",
        "repo": "https://github.com/jbloomAus/SAELens",
        "license": "MIT",
        "package": "saelens",
        "available": _SAELENS_AVAILABLE,
        "load_error": _SAELENS_IMPORT_ERROR,
        "capabilities": [
            "is_saelens_available",
            "saelens_memory_add",
            "saelens_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_saelens_available",
    "saelens_memory_add",
    "saelens_memory_search",
    "saelens_get_info",
]

if _SAELENS_AVAILABLE:
    _logger.info("SAELens integration loaded")
else:
    _logger.debug("SAELens not available - no-op bridge")
