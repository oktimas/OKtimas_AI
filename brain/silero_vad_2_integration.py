"""snakers4/silero-vad integration for OKTIMAS.

snakers4/silero-vad (MIT License) [1068] — optional Python package bridge with OKTIMAS memory.
https://github.com/snakers4/silero-vad

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SILERO_VAD_2_AVAILABLE = False
_SILERO_VAD_2_IMPORT_ERROR = None
try:
    import silero_vad  # type: ignore
    _SILERO_VAD_2_AVAILABLE = True
    _SILERO_VAD_2_IMPORT_ERROR = None
except BaseException as exc:
    _SILERO_VAD_2_AVAILABLE = False
    _SILERO_VAD_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.silero_vad_2")
_ENV_REQUIRED = ()


def is_silero_vad_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SILERO_VAD_2_AVAILABLE


def silero_vad_2_memory_add(text: str, namespace: str = "silero_vad_2") -> str:
    """Store a note in the OKTIMAS memory layer under the snakers4/silero-vad namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def silero_vad_2_memory_search(query: str, namespace: str = "silero_vad_2", k: int = 3) -> list:
    """Search OKTIMAS memory for snakers4/silero-vad notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def silero_vad_2_get_info() -> dict:
    """Return snakers4/silero-vad integration info for discovery/registry."""
    info = {
        "name": "snakers4/silero-vad",
        "repo": "https://github.com/snakers4/silero-vad",
        "license": "MIT License",
        "package": "silero-vad",
        "available": _SILERO_VAD_2_AVAILABLE,
        "load_error": _SILERO_VAD_2_IMPORT_ERROR,
        "capabilities": [
            "is_silero_vad_2_available",
            "silero_vad_2_memory_add",
            "silero_vad_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_silero_vad_2_available",
    "silero_vad_2_memory_add",
    "silero_vad_2_memory_search",
    "silero_vad_2_get_info",
]

if _SILERO_VAD_2_AVAILABLE:
    _logger.info("snakers4/silero-vad integration loaded")
else:
    _logger.debug("snakers4/silero-vad not available - no-op bridge")
