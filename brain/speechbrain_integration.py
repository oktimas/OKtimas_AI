"""SpeechBrain integration for OKTIMAS.

SpeechBrain (Apache-2.0) [716] — optional Python package bridge with OKTIMAS memory.
https://github.com/speechbrain/speechbrain

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SPEECHBRAIN_AVAILABLE = False
_SPEECHBRAIN_IMPORT_ERROR = None
try:
    import speechbrain  # type: ignore
    _SPEECHBRAIN_AVAILABLE = True
    _SPEECHBRAIN_IMPORT_ERROR = None
except BaseException as exc:
    _SPEECHBRAIN_AVAILABLE = False
    _SPEECHBRAIN_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.speechbrain")
_ENV_REQUIRED = ()


def is_speechbrain_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SPEECHBRAIN_AVAILABLE


def speechbrain_memory_add(text: str, namespace: str = "speechbrain") -> str:
    """Store a note in the OKTIMAS memory layer under the SpeechBrain namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def speechbrain_memory_search(query: str, namespace: str = "speechbrain", k: int = 3) -> list:
    """Search OKTIMAS memory for SpeechBrain notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def speechbrain_get_info() -> dict:
    """Return SpeechBrain integration info for discovery/registry."""
    info = {
        "name": "SpeechBrain",
        "repo": "https://github.com/speechbrain/speechbrain",
        "license": "Apache-2.0",
        "package": "speechbrain",
        "available": _SPEECHBRAIN_AVAILABLE,
        "load_error": _SPEECHBRAIN_IMPORT_ERROR,
        "capabilities": [
            "is_speechbrain_available",
            "speechbrain_memory_add",
            "speechbrain_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_speechbrain_available",
    "speechbrain_memory_add",
    "speechbrain_memory_search",
    "speechbrain_get_info",
]

if _SPEECHBRAIN_AVAILABLE:
    _logger.info("SpeechBrain integration loaded")
else:
    _logger.debug("SpeechBrain not available - no-op bridge")
