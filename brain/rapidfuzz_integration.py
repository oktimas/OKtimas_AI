"""rapidfuzz integration for OKTIMAS.

rapidfuzz (unverified) [1602] — optional Python package bridge with OKTIMAS memory.
https://github.com/rapidfuzz/RapidFuzz

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_RAPIDFUZZ_AVAILABLE = False
_RAPIDFUZZ_IMPORT_ERROR = None
try:
    import rapidfuzz  # type: ignore
    _RAPIDFUZZ_AVAILABLE = True
    _RAPIDFUZZ_IMPORT_ERROR = None
except BaseException as exc:
    _RAPIDFUZZ_AVAILABLE = False
    _RAPIDFUZZ_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.rapidfuzz")
_ENV_REQUIRED = ()


def is_rapidfuzz_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _RAPIDFUZZ_AVAILABLE


def rapidfuzz_memory_add(text: str, namespace: str = "rapidfuzz") -> str:
    """Store a note in the OKTIMAS memory layer under the rapidfuzz namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rapidfuzz_memory_search(query: str, namespace: str = "rapidfuzz", k: int = 3) -> list:
    """Search OKTIMAS memory for rapidfuzz notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rapidfuzz_get_info() -> dict:
    """Return rapidfuzz integration info for discovery/registry."""
    info = {
        "name": "rapidfuzz",
        "repo": "https://github.com/rapidfuzz/RapidFuzz",
        "license": "unverified",
        "package": "RapidFuzz",
        "available": _RAPIDFUZZ_AVAILABLE,
        "load_error": _RAPIDFUZZ_IMPORT_ERROR,
        "capabilities": [
            "is_rapidfuzz_available",
            "rapidfuzz_memory_add",
            "rapidfuzz_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_rapidfuzz_available",
    "rapidfuzz_memory_add",
    "rapidfuzz_memory_search",
    "rapidfuzz_get_info",
]

if _RAPIDFUZZ_AVAILABLE:
    _logger.info("rapidfuzz integration loaded")
else:
    _logger.debug("rapidfuzz not available - no-op bridge")
