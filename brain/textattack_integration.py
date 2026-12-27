"""TextAttack integration for OKTIMAS.

TextAttack (MIT) [B223] — optional Python package bridge with OKTIMAS memory.
https://github.com/QData/TextAttack

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TEXTATTACK_AVAILABLE = False
_TEXTATTACK_IMPORT_ERROR = None
try:
    import textattack  # type: ignore
    _TEXTATTACK_AVAILABLE = True
    _TEXTATTACK_IMPORT_ERROR = None
except Exception as exc:
    _TEXTATTACK_AVAILABLE = False
    _TEXTATTACK_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.textattack")
_ENV_REQUIRED = ()


def is_textattack_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TEXTATTACK_AVAILABLE


def textattack_memory_add(text: str, namespace: str = "textattack") -> str:
    """Store a note in the OKTIMAS memory layer under the TextAttack namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def textattack_memory_search(query: str, namespace: str = "textattack", k: int = 3) -> list:
    """Search OKTIMAS memory for TextAttack notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def textattack_get_info() -> dict:
    """Return TextAttack integration info for discovery/registry."""
    info = {
        "name": "TextAttack",
        "repo": "https://github.com/QData/TextAttack",
        "license": "MIT",
        "package": "textattack",
        "available": _TEXTATTACK_AVAILABLE,
        "load_error": _TEXTATTACK_IMPORT_ERROR,
        "capabilities": [
            "is_textattack_available",
            "textattack_memory_add",
            "textattack_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_textattack_available",
    "textattack_memory_add",
    "textattack_memory_search",
    "textattack_get_info",
]

if _TEXTATTACK_AVAILABLE:
    _logger.info("TextAttack integration loaded")
else:
    _logger.debug("TextAttack not available - no-op bridge")
