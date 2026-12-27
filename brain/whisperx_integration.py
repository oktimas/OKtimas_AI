"""WhisperX integration for OKTIMAS.

WhisperX (BSD-2-Clause) [713] — optional Python package bridge with OKTIMAS memory.
https://github.com/m-bain/whisperX

License: BSD-2-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_WHISPERX_AVAILABLE = False
_WHISPERX_IMPORT_ERROR = None
try:
    import whisperx  # type: ignore
    _WHISPERX_AVAILABLE = True
    _WHISPERX_IMPORT_ERROR = None
except BaseException as exc:
    _WHISPERX_AVAILABLE = False
    _WHISPERX_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.whisperx")
_ENV_REQUIRED = ()


def is_whisperx_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _WHISPERX_AVAILABLE


def whisperx_memory_add(text: str, namespace: str = "whisperx") -> str:
    """Store a note in the OKTIMAS memory layer under the WhisperX namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def whisperx_memory_search(query: str, namespace: str = "whisperx", k: int = 3) -> list:
    """Search OKTIMAS memory for WhisperX notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def whisperx_get_info() -> dict:
    """Return WhisperX integration info for discovery/registry."""
    info = {
        "name": "WhisperX",
        "repo": "https://github.com/m-bain/whisperX",
        "license": "BSD-2-Clause",
        "package": "whisperx",
        "available": _WHISPERX_AVAILABLE,
        "load_error": _WHISPERX_IMPORT_ERROR,
        "capabilities": [
            "is_whisperx_available",
            "whisperx_memory_add",
            "whisperx_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_whisperx_available",
    "whisperx_memory_add",
    "whisperx_memory_search",
    "whisperx_get_info",
]

if _WHISPERX_AVAILABLE:
    _logger.info("WhisperX integration loaded")
else:
    _logger.debug("WhisperX not available - no-op bridge")
