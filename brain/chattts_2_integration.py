"""2noise/ChatTTS integration for OKTIMAS.

2noise/ChatTTS (AGPLv3+) [1246] — optional Python package bridge with OKTIMAS memory.
https://github.com/2noise/ChatTTS

License: AGPLv3+. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CHATTTS_2_AVAILABLE = False
_CHATTTS_2_IMPORT_ERROR = None
try:
    import ChatTTS  # type: ignore
    _CHATTTS_2_AVAILABLE = True
    _CHATTTS_2_IMPORT_ERROR = None
except BaseException as exc:
    _CHATTTS_2_AVAILABLE = False
    _CHATTTS_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.chattts_2")
_ENV_REQUIRED = ()


def is_chattts_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CHATTTS_2_AVAILABLE


def chattts_2_memory_add(text: str, namespace: str = "chattts_2") -> str:
    """Store a note in the OKTIMAS memory layer under the 2noise/ChatTTS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chattts_2_memory_search(query: str, namespace: str = "chattts_2", k: int = 3) -> list:
    """Search OKTIMAS memory for 2noise/ChatTTS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chattts_2_get_info() -> dict:
    """Return 2noise/ChatTTS integration info for discovery/registry."""
    info = {
        "name": "2noise/ChatTTS",
        "repo": "https://github.com/2noise/ChatTTS",
        "license": "AGPLv3+",
        "package": "ChatTTS",
        "available": _CHATTTS_2_AVAILABLE,
        "load_error": _CHATTTS_2_IMPORT_ERROR,
        "capabilities": [
            "is_chattts_2_available",
            "chattts_2_memory_add",
            "chattts_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_chattts_2_available",
    "chattts_2_memory_add",
    "chattts_2_memory_search",
    "chattts_2_get_info",
]

if _CHATTTS_2_AVAILABLE:
    _logger.info("2noise/ChatTTS integration loaded")
else:
    _logger.debug("2noise/ChatTTS not available - no-op bridge")
