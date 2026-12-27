"""AI4Bharat/IndicTrans2 integration for OKTIMAS.

AI4Bharat/IndicTrans2 (MIT) [1109] — optional Python package bridge with OKTIMAS memory.
https://github.com/AI4Bharat/IndicTrans2

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_INDICTRANS2_AVAILABLE = False
_INDICTRANS2_IMPORT_ERROR = None
try:
    import indictrans2  # type: ignore
    _INDICTRANS2_AVAILABLE = True
    _INDICTRANS2_IMPORT_ERROR = None
except BaseException as exc:
    _INDICTRANS2_AVAILABLE = False
    _INDICTRANS2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.indictrans2")
_ENV_REQUIRED = ()


def is_indictrans2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _INDICTRANS2_AVAILABLE


def indictrans2_memory_add(text: str, namespace: str = "indictrans2") -> str:
    """Store a note in the OKTIMAS memory layer under the AI4Bharat/IndicTrans2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def indictrans2_memory_search(query: str, namespace: str = "indictrans2", k: int = 3) -> list:
    """Search OKTIMAS memory for AI4Bharat/IndicTrans2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def indictrans2_get_info() -> dict:
    """Return AI4Bharat/IndicTrans2 integration info for discovery/registry."""
    info = {
        "name": "AI4Bharat/IndicTrans2",
        "repo": "https://github.com/AI4Bharat/IndicTrans2",
        "license": "MIT",
        "package": "IndicTrans2",
        "available": _INDICTRANS2_AVAILABLE,
        "load_error": _INDICTRANS2_IMPORT_ERROR,
        "capabilities": [
            "is_indictrans2_available",
            "indictrans2_memory_add",
            "indictrans2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_indictrans2_available",
    "indictrans2_memory_add",
    "indictrans2_memory_search",
    "indictrans2_get_info",
]

if _INDICTRANS2_AVAILABLE:
    _logger.info("AI4Bharat/IndicTrans2 integration loaded")
else:
    _logger.debug("AI4Bharat/IndicTrans2 not available - no-op bridge")
