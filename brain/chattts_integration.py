"""ChatTTS integration for OKTIMAS.

ChatTTS (AGPLv3+) [709] — optional Python package bridge with OKTIMAS memory.
https://github.com/2noise/ChatTTS

License: AGPLv3+. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CHATTTS_AVAILABLE = False
_CHATTTS_IMPORT_ERROR = None
try:
    import chattts  # type: ignore
    _CHATTTS_AVAILABLE = True
    _CHATTTS_IMPORT_ERROR = None
except BaseException as exc:
    _CHATTTS_AVAILABLE = False
    _CHATTTS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.chattts")
_ENV_REQUIRED = ()


def is_chattts_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CHATTTS_AVAILABLE


def chattts_memory_add(text: str, namespace: str = "chattts") -> str:
    """Store a note in the OKTIMAS memory layer under the ChatTTS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chattts_memory_search(query: str, namespace: str = "chattts", k: int = 3) -> list:
    """Search OKTIMAS memory for ChatTTS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chattts_get_info() -> dict:
    """Return ChatTTS integration info for discovery/registry."""
    info = {
        "name": "ChatTTS",
        "repo": "https://github.com/2noise/ChatTTS",
        "license": "AGPLv3+",
        "package": "chattts",
        "available": _CHATTTS_AVAILABLE,
        "load_error": _CHATTTS_IMPORT_ERROR,
        "capabilities": [
            "is_chattts_available",
            "chattts_memory_add",
            "chattts_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_chattts_available",
    "chattts_memory_add",
    "chattts_memory_search",
    "chattts_get_info",
]

if _CHATTTS_AVAILABLE:
    _logger.info("ChatTTS integration loaded")
else:
    _logger.debug("ChatTTS not available - no-op bridge")
