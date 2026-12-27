"""m-bain/whisperX integration for OKTIMAS.

m-bain/whisperX (BSD-2-Clause) [1085] — optional Python package bridge with OKTIMAS memory.
https://github.com/m-bain/whisperX

License: BSD-2-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_WHISPERX_2_AVAILABLE = False
_WHISPERX_2_IMPORT_ERROR = None
try:
    import whisperx  # type: ignore
    _WHISPERX_2_AVAILABLE = True
    _WHISPERX_2_IMPORT_ERROR = None
except BaseException as exc:
    _WHISPERX_2_AVAILABLE = False
    _WHISPERX_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.whisperx_2")
_ENV_REQUIRED = ()


def is_whisperx_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _WHISPERX_2_AVAILABLE


def whisperx_2_memory_add(text: str, namespace: str = "whisperx_2") -> str:
    """Store a note in the OKTIMAS memory layer under the m-bain/whisperX namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def whisperx_2_memory_search(query: str, namespace: str = "whisperx_2", k: int = 3) -> list:
    """Search OKTIMAS memory for m-bain/whisperX notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def whisperx_2_get_info() -> dict:
    """Return m-bain/whisperX integration info for discovery/registry."""
    info = {
        "name": "m-bain/whisperX",
        "repo": "https://github.com/m-bain/whisperX",
        "license": "BSD-2-Clause",
        "package": "whisperx",
        "available": _WHISPERX_2_AVAILABLE,
        "load_error": _WHISPERX_2_IMPORT_ERROR,
        "capabilities": [
            "is_whisperx_2_available",
            "whisperx_2_memory_add",
            "whisperx_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_whisperx_2_available",
    "whisperx_2_memory_add",
    "whisperx_2_memory_search",
    "whisperx_2_get_info",
]

if _WHISPERX_2_AVAILABLE:
    _logger.info("m-bain/whisperX integration loaded")
else:
    _logger.debug("m-bain/whisperX not available - no-op bridge")
