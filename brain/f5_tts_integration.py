"""F5-TTS integration for OKTIMAS.

F5-TTS (MIT License) [707] — optional Python package bridge with OKTIMAS memory.
https://github.com/SWivid/F5-TTS

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_F5_TTS_AVAILABLE = False
_F5_TTS_IMPORT_ERROR = None
try:
    import f5_tts  # type: ignore
    _F5_TTS_AVAILABLE = True
    _F5_TTS_IMPORT_ERROR = None
except BaseException as exc:
    _F5_TTS_AVAILABLE = False
    _F5_TTS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.f5_tts")
_ENV_REQUIRED = ()


def is_f5_tts_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _F5_TTS_AVAILABLE


def f5_tts_memory_add(text: str, namespace: str = "f5_tts") -> str:
    """Store a note in the OKTIMAS memory layer under the F5-TTS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def f5_tts_memory_search(query: str, namespace: str = "f5_tts", k: int = 3) -> list:
    """Search OKTIMAS memory for F5-TTS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def f5_tts_get_info() -> dict:
    """Return F5-TTS integration info for discovery/registry."""
    info = {
        "name": "F5-TTS",
        "repo": "https://github.com/SWivid/F5-TTS",
        "license": "MIT License",
        "package": "f5-tts",
        "available": _F5_TTS_AVAILABLE,
        "load_error": _F5_TTS_IMPORT_ERROR,
        "capabilities": [
            "is_f5_tts_available",
            "f5_tts_memory_add",
            "f5_tts_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_f5_tts_available",
    "f5_tts_memory_add",
    "f5_tts_memory_search",
    "f5_tts_get_info",
]

if _F5_TTS_AVAILABLE:
    _logger.info("F5-TTS integration loaded")
else:
    _logger.debug("F5-TTS not available - no-op bridge")
