"""pyannote/pyannote-audio integration for OKTIMAS.

pyannote/pyannote-audio (unverified) [1086] — optional Python package bridge with OKTIMAS memory.
https://github.com/pyannote/pyannote-audio

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYANNOTE_AUDIO_2_AVAILABLE = False
_PYANNOTE_AUDIO_2_IMPORT_ERROR = None
try:
    import pyannote.audio  # type: ignore
    _PYANNOTE_AUDIO_2_AVAILABLE = True
    _PYANNOTE_AUDIO_2_IMPORT_ERROR = None
except BaseException as exc:
    _PYANNOTE_AUDIO_2_AVAILABLE = False
    _PYANNOTE_AUDIO_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pyannote_audio_2")
_ENV_REQUIRED = ()


def is_pyannote_audio_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYANNOTE_AUDIO_2_AVAILABLE


def pyannote_audio_2_memory_add(text: str, namespace: str = "pyannote_audio_2") -> str:
    """Store a note in the OKTIMAS memory layer under the pyannote/pyannote-audio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pyannote_audio_2_memory_search(query: str, namespace: str = "pyannote_audio_2", k: int = 3) -> list:
    """Search OKTIMAS memory for pyannote/pyannote-audio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pyannote_audio_2_get_info() -> dict:
    """Return pyannote/pyannote-audio integration info for discovery/registry."""
    info = {
        "name": "pyannote/pyannote-audio",
        "repo": "https://github.com/pyannote/pyannote-audio",
        "license": "unverified",
        "package": "pyannote.audio",
        "available": _PYANNOTE_AUDIO_2_AVAILABLE,
        "load_error": _PYANNOTE_AUDIO_2_IMPORT_ERROR,
        "capabilities": [
            "is_pyannote_audio_2_available",
            "pyannote_audio_2_memory_add",
            "pyannote_audio_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pyannote_audio_2_available",
    "pyannote_audio_2_memory_add",
    "pyannote_audio_2_memory_search",
    "pyannote_audio_2_get_info",
]

if _PYANNOTE_AUDIO_2_AVAILABLE:
    _logger.info("pyannote/pyannote-audio integration loaded")
else:
    _logger.debug("pyannote/pyannote-audio not available - no-op bridge")
