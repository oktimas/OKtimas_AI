"""coqui-ai/TTS integration for OKTIMAS.

coqui-ai/TTS (MPL-2.0) [1077] — optional Python package bridge with OKTIMAS memory.
https://github.com/coqui-ai/TTS

License: MPL-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TTS_AVAILABLE = False
_TTS_IMPORT_ERROR = None
try:
    import tts  # type: ignore
    _TTS_AVAILABLE = True
    _TTS_IMPORT_ERROR = None
except BaseException as exc:
    _TTS_AVAILABLE = False
    _TTS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.tts")
_ENV_REQUIRED = ()


def is_tts_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TTS_AVAILABLE


def tts_memory_add(text: str, namespace: str = "tts") -> str:
    """Store a note in the OKTIMAS memory layer under the coqui-ai/TTS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tts_memory_search(query: str, namespace: str = "tts", k: int = 3) -> list:
    """Search OKTIMAS memory for coqui-ai/TTS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tts_get_info() -> dict:
    """Return coqui-ai/TTS integration info for discovery/registry."""
    info = {
        "name": "coqui-ai/TTS",
        "repo": "https://github.com/coqui-ai/TTS",
        "license": "MPL-2.0",
        "package": "TTS",
        "available": _TTS_AVAILABLE,
        "load_error": _TTS_IMPORT_ERROR,
        "capabilities": [
            "is_tts_available",
            "tts_memory_add",
            "tts_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_tts_available",
    "tts_memory_add",
    "tts_memory_search",
    "tts_get_info",
]

if _TTS_AVAILABLE:
    _logger.info("coqui-ai/TTS integration loaded")
else:
    _logger.debug("coqui-ai/TTS not available - no-op bridge")
