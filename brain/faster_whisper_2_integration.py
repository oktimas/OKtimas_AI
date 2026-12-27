"""SYSTRAN/faster-whisper integration for OKTIMAS.

SYSTRAN/faster-whisper (MIT) [1071] — optional Python package bridge with OKTIMAS memory.
https://github.com/SYSTRAN/faster-whisper

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FASTER_WHISPER_2_AVAILABLE = False
_FASTER_WHISPER_2_IMPORT_ERROR = None
try:
    import faster_whisper  # type: ignore
    _FASTER_WHISPER_2_AVAILABLE = True
    _FASTER_WHISPER_2_IMPORT_ERROR = None
except BaseException as exc:
    _FASTER_WHISPER_2_AVAILABLE = False
    _FASTER_WHISPER_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.faster_whisper_2")
_ENV_REQUIRED = ()


def is_faster_whisper_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FASTER_WHISPER_2_AVAILABLE


def faster_whisper_2_memory_add(text: str, namespace: str = "faster_whisper_2") -> str:
    """Store a note in the OKTIMAS memory layer under the SYSTRAN/faster-whisper namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def faster_whisper_2_memory_search(query: str, namespace: str = "faster_whisper_2", k: int = 3) -> list:
    """Search OKTIMAS memory for SYSTRAN/faster-whisper notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def faster_whisper_2_get_info() -> dict:
    """Return SYSTRAN/faster-whisper integration info for discovery/registry."""
    info = {
        "name": "SYSTRAN/faster-whisper",
        "repo": "https://github.com/SYSTRAN/faster-whisper",
        "license": "MIT",
        "package": "faster-whisper",
        "available": _FASTER_WHISPER_2_AVAILABLE,
        "load_error": _FASTER_WHISPER_2_IMPORT_ERROR,
        "capabilities": [
            "is_faster_whisper_2_available",
            "faster_whisper_2_memory_add",
            "faster_whisper_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_faster_whisper_2_available",
    "faster_whisper_2_memory_add",
    "faster_whisper_2_memory_search",
    "faster_whisper_2_get_info",
]

if _FASTER_WHISPER_2_AVAILABLE:
    _logger.info("SYSTRAN/faster-whisper integration loaded")
else:
    _logger.debug("SYSTRAN/faster-whisper not available - no-op bridge")
