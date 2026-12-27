"""paperscraper integration for OKTIMAS.

paperscraper (unverified) [1038] — optional Python package bridge with OKTIMAS memory.
https://github.com/jannisborn/paperscraper

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PAPERSCRAPER_AVAILABLE = False
_PAPERSCRAPER_IMPORT_ERROR = None
try:
    import paperscraper  # type: ignore
    _PAPERSCRAPER_AVAILABLE = True
    _PAPERSCRAPER_IMPORT_ERROR = None
except BaseException as exc:
    _PAPERSCRAPER_AVAILABLE = False
    _PAPERSCRAPER_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.paperscraper")
_ENV_REQUIRED = ()


def is_paperscraper_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PAPERSCRAPER_AVAILABLE


def paperscraper_memory_add(text: str, namespace: str = "paperscraper") -> str:
    """Store a note in the OKTIMAS memory layer under the paperscraper namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def paperscraper_memory_search(query: str, namespace: str = "paperscraper", k: int = 3) -> list:
    """Search OKTIMAS memory for paperscraper notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def paperscraper_get_info() -> dict:
    """Return paperscraper integration info for discovery/registry."""
    info = {
        "name": "paperscraper",
        "repo": "https://github.com/jannisborn/paperscraper",
        "license": "unverified",
        "package": "paperscraper",
        "available": _PAPERSCRAPER_AVAILABLE,
        "load_error": _PAPERSCRAPER_IMPORT_ERROR,
        "capabilities": [
            "is_paperscraper_available",
            "paperscraper_memory_add",
            "paperscraper_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_paperscraper_available",
    "paperscraper_memory_add",
    "paperscraper_memory_search",
    "paperscraper_get_info",
]

if _PAPERSCRAPER_AVAILABLE:
    _logger.info("paperscraper integration loaded")
else:
    _logger.debug("paperscraper not available - no-op bridge")
