"""QwenPaw integration for OKTIMAS.

QwenPaw (Apache-2.0) [77] — optional Python package bridge with OKTIMAS memory.
https://github.com/agentscope-ai/QwenPaw

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_QWENPAW_I_AVAILABLE = False
_QWENPAW_I_IMPORT_ERROR = None
try:
    import qwenpaw  # type: ignore
    _QWENPAW_I_AVAILABLE = True
    _QWENPAW_I_IMPORT_ERROR = None
except BaseException as exc:
    _QWENPAW_I_AVAILABLE = False
    _QWENPAW_I_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.qwenpaw_i")
_ENV_REQUIRED = ('QWENPAW_I_URL',)


def is_qwenpaw_i_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _QWENPAW_I_AVAILABLE


def qwenpaw_i_memory_add(text: str, namespace: str = "qwenpaw_i") -> str:
    """Store a note in the OKTIMAS memory layer under the QwenPaw namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def qwenpaw_i_memory_search(query: str, namespace: str = "qwenpaw_i", k: int = 3) -> list:
    """Search OKTIMAS memory for QwenPaw notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def qwenpaw_i_get_info() -> dict:
    """Return QwenPaw integration info for discovery/registry."""
    info = {
        "name": "QwenPaw",
        "repo": "https://github.com/agentscope-ai/QwenPaw",
        "license": "Apache-2.0",
        "package": "qwenpaw",
        "available": _QWENPAW_I_AVAILABLE,
        "load_error": _QWENPAW_I_IMPORT_ERROR,
        "capabilities": [
            "is_qwenpaw_i_available",
            "qwenpaw_i_memory_add",
            "qwenpaw_i_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_qwenpaw_i_available",
    "qwenpaw_i_memory_add",
    "qwenpaw_i_memory_search",
    "qwenpaw_i_get_info",
]

if _QWENPAW_I_AVAILABLE:
    _logger.info("QwenPaw integration loaded")
else:
    _logger.debug("QwenPaw not available - no-op bridge")
