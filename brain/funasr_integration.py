"""FunASR integration for OKTIMAS.

FunASR (The MIT License) [188] — optional Python package bridge with OKTIMAS memory.
https://github.com/modelscope/FunASR

License: The MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FUNASR_AVAILABLE = False
_FUNASR_IMPORT_ERROR = None
try:
    import funasr  # type: ignore
    _FUNASR_AVAILABLE = True
    _FUNASR_IMPORT_ERROR = None
except BaseException as exc:
    _FUNASR_AVAILABLE = False
    _FUNASR_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.funasr")
_ENV_REQUIRED = ('FUNASR_URL',)


def is_funasr_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FUNASR_AVAILABLE


def funasr_memory_add(text: str, namespace: str = "funasr") -> str:
    """Store a note in the OKTIMAS memory layer under the FunASR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def funasr_memory_search(query: str, namespace: str = "funasr", k: int = 3) -> list:
    """Search OKTIMAS memory for FunASR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def funasr_get_info() -> dict:
    """Return FunASR integration info for discovery/registry."""
    info = {
        "name": "FunASR",
        "repo": "https://github.com/modelscope/FunASR",
        "license": "The MIT License",
        "package": "funasr",
        "available": _FUNASR_AVAILABLE,
        "load_error": _FUNASR_IMPORT_ERROR,
        "capabilities": [
            "is_funasr_available",
            "funasr_memory_add",
            "funasr_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_funasr_available",
    "funasr_memory_add",
    "funasr_memory_search",
    "funasr_get_info",
]

if _FUNASR_AVAILABLE:
    _logger.info("FunASR integration loaded")
else:
    _logger.debug("FunASR not available - no-op bridge")
