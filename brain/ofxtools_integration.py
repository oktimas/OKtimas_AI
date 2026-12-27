"""ofxtools integration for OKTIMAS.

ofxtools (unverified) [1554] — optional Python package bridge with OKTIMAS memory.
https://github.com/csingley/ofxtools

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OFXTOOLS_AVAILABLE = False
_OFXTOOLS_IMPORT_ERROR = None
try:
    import ofxtools  # type: ignore
    _OFXTOOLS_AVAILABLE = True
    _OFXTOOLS_IMPORT_ERROR = None
except BaseException as exc:
    _OFXTOOLS_AVAILABLE = False
    _OFXTOOLS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.ofxtools")
_ENV_REQUIRED = ()


def is_ofxtools_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OFXTOOLS_AVAILABLE


def ofxtools_memory_add(text: str, namespace: str = "ofxtools") -> str:
    """Store a note in the OKTIMAS memory layer under the ofxtools namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ofxtools_memory_search(query: str, namespace: str = "ofxtools", k: int = 3) -> list:
    """Search OKTIMAS memory for ofxtools notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ofxtools_get_info() -> dict:
    """Return ofxtools integration info for discovery/registry."""
    info = {
        "name": "ofxtools",
        "repo": "https://github.com/csingley/ofxtools",
        "license": "unverified",
        "package": "ofxtools",
        "available": _OFXTOOLS_AVAILABLE,
        "load_error": _OFXTOOLS_IMPORT_ERROR,
        "capabilities": [
            "is_ofxtools_available",
            "ofxtools_memory_add",
            "ofxtools_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_ofxtools_available",
    "ofxtools_memory_add",
    "ofxtools_memory_search",
    "ofxtools_get_info",
]

if _OFXTOOLS_AVAILABLE:
    _logger.info("ofxtools integration loaded")
else:
    _logger.debug("ofxtools not available - no-op bridge")
