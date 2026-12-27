"""decord integration for OKTIMAS.

decord (APACHE) [137] — optional Python package bridge with OKTIMAS memory.
https://github.com/dmlc/decord

License: APACHE. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DECORD_AVAILABLE = False
_DECORD_IMPORT_ERROR = None
try:
    import decord  # type: ignore
    _DECORD_AVAILABLE = True
    _DECORD_IMPORT_ERROR = None
except BaseException as exc:
    _DECORD_AVAILABLE = False
    _DECORD_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.decord")
_ENV_REQUIRED = ('DECORD_URL',)


def is_decord_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DECORD_AVAILABLE


def decord_memory_add(text: str, namespace: str = "decord") -> str:
    """Store a note in the OKTIMAS memory layer under the decord namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def decord_memory_search(query: str, namespace: str = "decord", k: int = 3) -> list:
    """Search OKTIMAS memory for decord notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def decord_get_info() -> dict:
    """Return decord integration info for discovery/registry."""
    info = {
        "name": "decord",
        "repo": "https://github.com/dmlc/decord",
        "license": "APACHE",
        "package": "decord",
        "available": _DECORD_AVAILABLE,
        "load_error": _DECORD_IMPORT_ERROR,
        "capabilities": [
            "is_decord_available",
            "decord_memory_add",
            "decord_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_decord_available",
    "decord_memory_add",
    "decord_memory_search",
    "decord_get_info",
]

if _DECORD_AVAILABLE:
    _logger.info("decord integration loaded")
else:
    _logger.debug("decord not available - no-op bridge")
